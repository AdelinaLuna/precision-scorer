"""PROTOTYPE, throwaway: how exact must the hole position be for rings.py to score it? Run: python jitter.py"""

import json
from multiprocessing import Pool

import cv2
import numpy as np

import rings


ERRORS = (0, 0.25, 0.5, 1, 2.5)


def one(item):
    file, t = item
    rng = np.random.default_rng(1)
    s = t["px_per_mm"]
    gray = cv2.GaussianBlur(cv2.imread(str(rings.PHOTOS / file), 0), (0, 0), 0.1 * s).astype(np.float32)
    out = []
    for error in ERRORS:
        for _ in range(5 if error else 1):
            a = rng.uniform(0, 6.283)
            hole = np.array(t["hole"], float) + error * s * np.array([np.cos(a), np.sin(a)])
            # The starting centre and scale are made rough too: 1 mm and 4 % off.
            gaps = rings.edges(gray, np.array(t["bull"]) + rng.uniform(-1, 1, 2) * s, s * rng.uniform(0.96, 1.04), hole)
            value = next((v for v, gap in gaps.items() if gap <= 0), 0)
            out.append((error, (10 if value == "X" else value) in t["values"],
                        min(map(abs, gaps.values())) < rings.FLAG_MM))
    return out


if __name__ == "__main__":
    truth = {}
    for marks in ("marks.json", "tv_capture_marks.json"):
        truth |= json.loads((rings.HERE / marks).read_text())
    with Pool(6) as pool:
        results = [r for photo in pool.map(one, truth.items()) for r in photo]
    for error in ERRORS:
        rows = [r for r in results if r[0] == error]
        print(f"hole off by {error} mm: value right {sum(r[1] for r in rows)}/{len(rows)}, "
              f"wrong and not flagged {sum(not r[1] and not r[2] for r in rows)}")
