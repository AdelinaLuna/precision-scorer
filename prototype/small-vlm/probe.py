"""PROTOTYPE, throwaway: can LFM2-VL or SmolVLM read a shot from a photo? See README.md.

    python probe.py LLAMA_SERVER MODEL.gguf MMPROJ.gguf [--cpu | --tv DIR | --tv-capture]

Four questions, easiest first: is there a hole in this patch, where is it, where is it on the whole photo,
what does it score. Raw answers go to out/, one file per model.
"""

import argparse
import base64
import json
import random
import re
import signal
import socket
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
PHOTOS = HERE.parent / "testdata/one-shot"
PORT = socket.create_server(("127.0.0.1", 0)).getsockname()[1]  # any free port, so models can run side by side
PATCH_MM = 40

IS_HOLE = "Is there a bullet hole torn through the paper in this image? Answer only yes or no."
TV_PROMPTS = [
    "This is a TV picture of a shooting target. Has a shot hit the part shown here? "
    "A hit is a small dark or bright spot. Answer only yes or no.",
    "This image shows part of a shooting target on a TV screen. Is there a bullet hole in it? "
    "A hole looks like a small dark or bright blob. Answer yes or no.",
    "A shooting target seen on a TV. Is there a bullet hole here? Answer yes or no."]
# Wording from the LFM2.5-VL model card, section "Visual grounding". SmolVLM documents no such prompt.
LOCATE = ('Detect all instances of: bullet hole. Response must be a JSON array: '
          '[{"label": ..., "bbox": [x1, y1, x2, y2]}, ...]. Coordinates are normalized to [0,1].')
SCORE = ("This paper shooting target has one bullet hole. The rings are worth 1 to 10 points, 10 at the centre. "
         "How many points is the shot worth? Answer only with the number.")
NEAR_LINE = ("This close-up shows a bullet hole in a shooting target with printed ring lines. "
             "Does the edge of the hole touch or nearly touch a ring line? Answer only yes or no.")

# Marked for this probe from the pixels: value(s), hole centre, target centre (all px of the photo), px per mm.
# gemini-2 accepts two values: the ragged hole touches the 4 line, a 4.5 mm pellet at its middle does not.
TRUTH = json.loads((HERE / "marks.json").read_text())


def ask(image, prompt, tokens):
    data = base64.b64encode(cv2.imencode(".png", image)[1]).decode()
    body = {"temperature": 0, "max_tokens": tokens, "messages": [{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{data}"}},
        {"type": "text", "text": prompt}]}]}
    request = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    start = time.time()
    with urllib.request.urlopen(request, timeout=600) as response:
        text = json.load(response)["choices"][0]["message"]["content"]
    return text, time.time() - start


def patch(photo, centre, scale, mm=PATCH_MM, px=512):
    """Square of mm around centre, resized to px. Returns (image, top-left, side in photo px)."""
    side = mm * scale
    corner = np.array(centre) - side / 2
    m = np.array([[px / side, 0, -corner[0] * px / side], [0, px / side, -corner[1] * px / side]])
    return cv2.warpAffine(photo, m, (px, px), flags=cv2.INTER_CUBIC), corner, side


def patches(photo, t, rng):
    """Two patches with the hole at a random place, two without it. Seeded, so every model gets the same ones."""
    h, w = photo.shape[:2]
    hole, bull, s = np.array(t["hole"]), np.array(t["bull"]), t["px_per_mm"]
    for _ in range(2):
        yield True, hole + [rng.uniform(-14, 14) * s, rng.uniform(-14, 14) * s]
    clean = [bull]  # an unshot centre, where the photo has one: "centre" must not mean "hole"
    while len(clean) < 200:
        a, r = rng.uniform(0, 6.283), rng.uniform(20, 60) * s
        clean.append(bull + [r * np.cos(a), r * np.sin(a)])
    far = PATCH_MM / 2 + 6
    ok = [c for c in clean if np.abs(c - hole).max() > far * s
          and (c > 5 * s).all() and c[0] < w - 5 * s and c[1] < h - 5 * s]
    for c in ok[:2]:
        yield False, c


def tv_patches(folder, seed):
    """Yields (photo name, has hole, patch). Marks are in px of the photo shrunk to 1400 px on its long side."""
    from PIL import Image, ImageOps
    from pillow_heif import register_heif_opener
    register_heif_opener()
    rng = random.Random(seed)
    for file, t in json.loads((HERE / "tv_marks.json").read_text()).items():
        photo = np.array(ImageOps.exif_transpose(Image.open(folder / file)).convert("RGB"))[:, :, ::-1]
        k = max(photo.shape[:2]) / 1400
        holes, bull, s = np.array(t["holes"]) * k, np.array(t["bull"]) * k, t["px_per_mm"] * k
        for hole in holes:
            for _ in range(2):
                yield file, True, patch(photo, hole + [rng.uniform(-14, 14) * s, rng.uniform(-14, 14) * s], s)[0]
        clean = 0
        while clean < 4:
            a, r = rng.uniform(0, 6.283), rng.uniform(25, 45) * s
            c = bull + [r * np.cos(a), r * np.sin(a)]
            if np.abs(holes - c).max(axis=1).min() > (PATCH_MM / 2 + 5) * s:
                clean += 1
                yield file, False, patch(photo, c, s)[0]


def run_tv(name, out, folder):
    sets = [p for seed in (11, 12, 13) for p in tv_patches(folder, seed)]
    log = []
    for prompt in [IS_HOLE, *TV_PROMPTS]:
        said = [(f, h, ask(image, prompt, 10)[0]) for f, h, image in sets]
        log += [[prompt, *a] for a in said]
        yes = {want: [a.strip().lower().startswith("yes") for _, h, a in said if h == want] for want in (True, False)}
        print(f"{name} TV: yes on {sum(yes[True])}/{len(yes[True])} with a hole, "
              f"{sum(yes[False])}/{len(yes[False])} without: {prompt[:60]}...")
    (out / f"{name}.tv.json").write_text(json.dumps(log, indent=1))


def run_capture(name, out):
    """The one-shot TV pictures. Models get the target cropped out, which is easier than the whole TV."""
    rng = random.Random(1)
    yes = {q: [] for q in [IS_HOLE, *TV_PROMPTS]}
    log, near, whole, scores, flags = [], [], [], [], []
    for file, t in json.loads((HERE / "tv_capture_marks.json").read_text()).items():
        photo = cv2.imread(str(PHOTOS / file))
        hole, bull, s = np.array(t["hole"]), np.array(t["bull"]), t["px_per_mm"]
        spots = [(has, c) for has, c in patches(photo, t, rng)]
        if t["values"] == [8]:  # far enough out to show the bullseye, where a hole was edited away, without the hole
            spots.append((False, bull + (bull - hole) / np.linalg.norm(hole - bull) * 13 * s))
        for has, centre in spots:
            image, corner, side = patch(photo, centre, s)
            for q in yes:
                text, _ = ask(image, q, 10)
                yes[q].append((has, text.strip().lower().startswith("yes")))
                log.append([file, has, q, text])
            if has:
                text, _ = ask(image, LOCATE, 300)
                near.append(hits(text, (hole - corner) * 512 / side, (512, 512), PATCH_MM / 512))
                log.append([file, has, "locate", text])
        target, corner, side = patch(photo, bull, s, 130, 1024)
        text, _ = ask(target, LOCATE, 300)
        whole.append(hits(text, (hole - corner) * 1024 / side, (1024, 1024), 130 / 1024))
        text2, _ = ask(target, SCORE, 10)
        number = re.search(r"\d+", text2)
        scores.append((t["values"], int(number[0]) if number else None))
        text3, _ = ask(patch(photo, hole, s, 20)[0], NEAR_LINE, 10)
        flags.append((t["flagged"], text3.strip().lower().startswith("yes")))
        log.append([file, "target", text, text2, text3])
    (out / f"{name}.capture.json").write_text(json.dumps(log, indent=1))
    print(f"\n{name}, one-shot TV pictures")
    for q, a in yes.items():
        print(f"1 hole in patch?   yes on {sum(y for h, y in a if h)}/{sum(h for h, _ in a)} with a hole, "
              f"{sum(y for h, y in a if not h)}/{sum(not h for h, _ in a)} without: {q[:45]}...")
    for label, found in (("patch", near), ("target", whole)):
        print(f"where, {label}: {sum(d is not None and d <= 4.5 for d, _ in found)}/{len(found)} within one pellet, "
              f"{sum(n for _, n in found)} false boxes")
    print(f"score, target: {sum(a in v for v, a in scores)}/{len(scores)} right, "
          f"(expected, answer) {[(v[0], a) for v, a in scores]}")
    print(f"near a line?   yes on {sum(y for f, y in flags if f)}/{sum(f for f, _ in flags)} flagged, "
          f"{sum(y for f, y in flags if not f)}/{sum(not f for f, _ in flags)} clean")


def run_cpu(name):
    file, t = next(iter(TRUTH.items()))
    photo = cv2.imread(str(PHOTOS / file))
    times = [ask(patch(photo, c, t["px_per_mm"])[0], IS_HOLE, 10)[1] for _, c in patches(photo, t, random.Random(1))]
    print(f"{name} CPU: seconds per yes/no answer {', '.join(f'{x:.1f}' for x in times)}")


def boxes(text):
    found = re.findall(r"\[\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*\]", text)
    return [[float(v.rstrip(".") or 0) for v in b] for b in found]


def hits(text, hole, size, mm_per_px):
    """(best distance in mm or None, boxes that miss by more than a pellet). Units other than 0..1 are given
    the benefit of the doubt: percent, thousandths and pixels are all tried."""
    found = boxes(text)
    if not found:
        return None, 0
    grids = [(1, 1)] if max(map(max, found)) <= 1 else [(100, 100), (1000, 1000), size]
    tries = []
    for gx, gy in grids:
        d = [np.hypot((b[0] + b[2]) / 2 / gx * size[0] - hole[0],
                      (b[1] + b[3]) / 2 / gy * size[1] - hole[1]) * mm_per_px for b in found]
        tries.append((min(d), sum(x > 4.5 for x in d)))
    return min(tries)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("server")
    ap.add_argument("model", type=Path)
    ap.add_argument("mmproj")
    ap.add_argument("--cpu", action="store_true", help="only time four yes/no answers without a GPU")
    ap.add_argument("--tv", type=Path, metavar="DIR", help="only ask 'is there a hole' on the TV photos in DIR")
    ap.add_argument("--tv-capture", action="store_true", help="the one-shot TV pictures instead of the paper ones")
    args = ap.parse_args()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    name = args.model.stem
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))  # so that a kill also stops the server
    server = subprocess.Popen([args.server, "-m", args.model, "--mmproj", args.mmproj, "--port", str(PORT),
                               "-c", "8192", "-np", "1", "--offline"]
                              + (["-ngl", "0", "--no-mmproj-offload", "--device", "none"] if args.cpu else ["-ngl", "99"]),
                              stdout=open(out / f"{name}.server.log", "w"), stderr=subprocess.STDOUT)
    try:
        while True:
            assert server.poll() is None, f"server stopped, see out/{name}.server.log"
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health")
                break
            except OSError:
                time.sleep(0.5)
        run_tv(name, out, args.tv) if args.tv else run_cpu(name) if args.cpu else run_capture(name, out) \
            if args.tv_capture else run(name, out)
    finally:
        server.terminate()
        server.wait()


def run(name, out):
    rng = random.Random(1)
    log, yes, near, whole, scores, seconds = [], [], [], [], [], {"patch": [], "photo": []}
    for file, t in TRUTH.items():
        photo = cv2.imread(str(PHOTOS / file))
        s = t["px_per_mm"]
        for has_hole, centre in patches(photo, t, rng):
            image, corner, side = patch(photo, centre, s)
            text, dt = ask(image, IS_HOLE, 10)
            seconds["patch"].append(dt)
            yes.append((has_hole, text.strip().lower().startswith("yes")))
            text2, _ = ask(image, LOCATE, 300)
            hole = (np.array(t["hole"]) - corner) * 512 / side
            near.append((has_hole, *hits(text2, hole, (512, 512), PATCH_MM / 512), len(boxes(text2))))
            log.append([file, "patch", has_hole, text, text2])
        k = min(1, 2048 / max(photo.shape[:2]))
        small = cv2.resize(photo, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        text, dt = ask(small, LOCATE, 300)
        seconds["photo"].append(dt)
        whole.append((t["values"], *hits(text, np.array(t["hole"]) * k, small.shape[1::-1], 1 / s / k)))
        text2, _ = ask(small, SCORE, 10)
        number = re.search(r"\d+", text2)
        scores.append((t["values"], int(number[0]) if number else None))
        log.append([file, "photo", t["values"], text, text2])
    (out / f"{name}.json").write_text(json.dumps(log, indent=1))

    print(f"\n{name}: seconds per patch {statistics.median(seconds['patch']):.1f}, "
          f"per whole photo {statistics.median(seconds['photo']):.1f}")
    holed, clean = [y for h, y in yes if h], [y for h, y in yes if not h]
    print(f"1 hole in patch?   says yes on {sum(holed)}/{len(holed)} with a hole, {sum(clean)}/{len(clean)} without")
    errors = [d for h, d, _, _ in near if h and d is not None and d <= 4.5]
    extra = sum(n for h, _, n, _ in near if h) + sum(n for h, _, _, n in near if not h)
    print(f"2 where, patch:    {len(errors)}/{len(holed)} within one pellet (blind guess: about 8%), {extra} false boxes"
          + (f", median error {statistics.median(errors):.1f} mm" if errors else ""))
    for label, tens in (("centre shots", True), ("other shots", False)):
        w = [(d, n) for v, d, n in whole if (v == [10]) == tens]
        c = [(v, a) for v, a in scores if (v == [10]) == tens]
        print(f"3 where, photo:    {label}: {sum(d is not None and d <= 4.5 for d, _ in w)}/{len(w)}, "
              f"{sum(n for _, n in w)} false boxes")
        print(f"4 score, photo:    {label}: {sum(a in v for v, a in c)}/{len(c)} right, answers {[a for _, a in c]}")


if __name__ == "__main__":
    main()
