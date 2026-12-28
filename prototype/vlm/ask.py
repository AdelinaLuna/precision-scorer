"""PROTOTYPE, throwaway: can a small VLM point at pellet holes? See README.md.

Needs llama-server running. Images stay on this machine.

    python ask.py TRUTH.json PHOTO_DIR [--out DIR]
"""

import argparse
import base64
import json
import re
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

URL = "http://127.0.0.1:8765/v1/chat/completions"
PROMPT = ("This is a close-up of a paper shooting target. Point at every pellet hole torn through the paper. "
          "Printed numbers and printed ring lines are not holes. "
          'Answer only with JSON: [{"point_2d": [x, y]}, ...]. Answer [] if there is no hole.')
TILE_PX = 1024
register_heif_opener()


def load(path):
    rgb = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return np.ascontiguousarray(np.asarray(rgb)[:, :, ::-1])


def point(image):
    """Ask the model. Returns [(x, y)] in image pixels, assuming Qwen's 0..1000 grid."""
    data = base64.b64encode(cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 95])[1]).decode()
    body = {"temperature": 0, "max_tokens": 600, "messages": [{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{data}"}},
        {"type": "text", "text": PROMPT}]}]}
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as response:
        text = json.load(response)["choices"][0]["message"]["content"]
    h, w = image.shape[:2]
    pairs = re.findall(r'point_2d"?\s*:\s*\[\s*([\d.]+)\s*,\s*([\d.]+)', text)
    return [(float(x) / 1000 * w, float(y) / 1000 * h) for x, y in pairs], text


def tiles(box, n):
    """n x n square-ish tiles over box=(x0, y0, x1, y1), overlapping by a fifth of a tile."""
    x0, y0, x1, y1 = box
    side = max(x1 - x0, y1 - y0) / (n - 0.2 * (n - 1))
    for row in range(n):
        for col in range(n):
            yield int(x0 + col * 0.8 * side), int(y0 + row * 0.8 * side), int(side)


def find_holes(photo, box, n, radius):
    found, seconds, raw = [], [], []
    for x, y, side in tiles(box, n):
        crop = photo[y:y + side, x:x + side]
        scale = TILE_PX / max(crop.shape[:2])
        big = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        start = time.time()
        points, text = point(big)
        seconds.append(time.time() - start)
        raw.append(text)
        for px, py in points:
            p = (x + px / scale, y + py / scale)
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > radius ** 2 for q in found):
                found.append(p)
    return found, seconds, raw


def match(truth, found, radius):
    """Greedy nearest match. Returns (matched distances, number of false points)."""
    pairs = sorted((((t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2) ** 0.5, i, j)
                   for i, t in enumerate(truth) for j, f in enumerate(found))
    used_t, used_f, distances = set(), set(), []
    for d, i, j in pairs:
        if d <= radius and i not in used_t and j not in used_f:
            used_t.add(i)
            used_f.add(j)
            distances.append(d)
    return distances, len(found) - len(used_f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("truth", help="JSON, coordinates in pixels of the photo shrunk to 1200 px on its long side")
    ap.add_argument("photos", type=Path)
    ap.add_argument("--grid", type=int, default=2)
    ap.add_argument("--out", type=Path, default=Path("out"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    totals = [0, 0, 0]
    errors, times = [], []
    for name, t in json.loads(Path(args.truth).read_text()).items():
        photo = load(args.photos / name)
        k = max(photo.shape[:2]) / 1200  # full-size pixels per truth pixel
        truth = [(x * k, y * k) for x, y in t["holes"]]
        radius = t["pellet_px"] * k * 0.75
        found, seconds, raw = find_holes(photo, [v * k for v in t["box"]], args.grid, radius)
        # Merged holes are not scored either way.
        ignore = [(x * k, y * k, r * k) for x, y, r in t.get("ignore", [])]
        counted = [f for f in found if all((f[0] - x) ** 2 + (f[1] - y) ** 2 > r * r for x, y, r in ignore)]
        distances, false = match(truth, counted, radius)
        totals = [totals[0] + len(distances), totals[1] + len(truth), totals[2] + false]
        errors += [d / (t["pellet_px"] * k) * 4.5 for d in distances]  # mm, a pellet is 4.5 mm
        times += seconds
        print(f"{name}: found {len(distances)}/{len(truth)}, false {false}, {sum(seconds):.0f} s", flush=True)
        for x, y in truth:
            cv2.circle(photo, (int(x), int(y)), int(radius), (0, 255, 0), 4)
        for x, y, r in ignore:
            cv2.circle(photo, (int(x), int(y)), int(r), (0, 200, 255), 4)
        for x, y in found:
            cv2.drawMarker(photo, (int(x), int(y)), (0, 0, 255), cv2.MARKER_CROSS, 60, 6)
        cv2.imwrite(str(args.out / f"{Path(name).stem}.jpg"), cv2.resize(photo, None, fx=1 / k, fy=1 / k))
        (args.out / f"{Path(name).stem}.txt").write_text("\n---\n".join(raw))
    errors.sort()
    print(f"TOTAL found {totals[0]}/{totals[1]}, false {totals[2]}")
    if errors:
        print(f"centre error mm: median {errors[len(errors) // 2]:.1f}, worst {errors[-1]:.1f} "
              f"(truth marked by eye); seconds per tile {sum(times) / len(times):.1f}")


if __name__ == "__main__":
    main()
