"""PROTOTYPE, throwaway: score and flag a hole by geometry alone, given where the hole is.

    python rings.py

Fits an ellipse to each printed line, so tilt needs no clicks, then measures how far a 4.5 mm pellet's edge is from
each one. The hole position and a rough target centre and scale come from the marks files, so this does not test
finding the hole.
"""

import json
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
PHOTOS = HERE.parent / "testdata/one-shot"
# Printed line radii in mm, nominal; only used to know where to look.
LINES = {"X": 2.5, 10: 5.2, 9: 13.2, 8: 21.2, 7: 29.2, 6: 37.2, 5: 45.2, 4: 53.2, 3: 61.2}
NINE = LINES[9]
PELLET = 2.25
FLAG_MM = 1.0  # "borderline" as defined in testdata/one-shot/README.md


def radius(ellipse, start, direction):
    """Distance from start to the ellipse along direction."""
    (x, y), (a, b), angle = ellipse
    t = np.radians(angle)
    m = np.diag([2 / a, 2 / b]) @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
    o, u = m @ (start - np.array([x, y])), m @ direction
    q, s, v = u @ u, 2 * o @ u, o @ o - 1
    return (-s + np.sqrt(s * s - 4 * q * v)) / (2 * q)


def fit(gray, start, scale, reaches):
    """Ellipse through the brightest points near ellipse start. None if too little of the line is visible."""
    ellipse = start
    for reach in reaches:  # mm to search either side
        c = np.array(ellipse[0])
        points = []
        for a in np.radians(np.arange(0, 360, 2)):
            d = np.array([np.cos(a), np.sin(a)])
            r = radius(ellipse, c, d)
            q = (c + np.arange(r - reach * scale, r + reach * scale, 0.5)[:, None] * d).astype(np.float32)
            p = cv2.remap(gray, q[:, 0][None], q[:, 1][None], cv2.INTER_LINEAR)[0]
            if 0 < p.argmax() < len(p) - 1 and p.max() - np.median(p) > 12:
                points.append(q[p.argmax()])
        for _ in range(4):
            if len(points) < 60:
                return None
            ellipse = cv2.fitEllipseDirect(np.array(points))
            c = np.array(ellipse[0])
            off = [abs(np.linalg.norm(p - c) - radius(ellipse, c, (p - c) / np.linalg.norm(p - c))) for p in points]
            points = [p for p, o in zip(points, off) if o <= max(0.3 * scale, 2 * np.median(off))]
    return ellipse


def edges(gray, bull, scale, hole):
    """{line: mm from the line to the pellet's nearest edge}, negative once the pellet touches it."""
    circle = (tuple(map(float, bull)), (2 * NINE * scale,) * 2, 0.0)
    nine = fit(gray, circle, scale, (2.0, 0.8))
    c = np.array(nine[0])
    distance = np.linalg.norm(hole - c)
    d = (hole - c) / max(distance, 1e-9)
    local = radius(nine, c, d) / NINE  # px per mm towards the hole
    found, last = {}, nine
    for line, r in LINES.items():
        near = 9 if line in ("X", 10) else line + 1
        base, base_r = (nine, NINE) if line in ("X", 10, 9) else (last, LINES[near])
        guess = (base[0], tuple(v * r / base_r for v in base[1]), base[2])
        # The 3 line is black on white, so it is placed one ring beyond the 4 line.
        ring = nine if line == 9 else None if line == 3 else fit(gray, guess, scale, (0.9,))
        last = ring or guess
        found[line] = (distance - radius(last, c, d)) / local - PELLET
    return found


def main():
    for marks in ("marks.json", "tv_capture_marks.json"):
        truth = json.loads((HERE / marks).read_text())
        right = agree = missed = 0
        print(f"\n{marks}")
        for file, t in truth.items():
            gray = cv2.imread(str(PHOTOS / file), cv2.IMREAD_GRAYSCALE)
            s = t["px_per_mm"]
            gray = cv2.GaussianBlur(gray, (0, 0), 0.1 * s).astype(np.float32)
            gaps = edges(gray, t["bull"], s, np.array(t["hole"], float))
            value = next((v for v, gap in gaps.items() if gap <= 0), 0)
            line, gap = min(gaps.items(), key=lambda x: abs(x[1]))
            flag = abs(gap) < FLAG_MM
            right += (10 if value == "X" else value) in t["values"]
            agree += flag == t["flagged"]
            missed += t["flagged"] and not flag
            note = "" if flag == t["flagged"] else f"  <- you: {'flag' if t['flagged'] else 'clean'}"
            print(f"{file[-46:]:47} {value!s:>2} (expected {t['values']}), edge {gap:+.1f} mm from the {line} line, "
                  f"{'FLAG' if flag else 'clean'}{note}")
        print(f"value right {right}/{len(truth)}, flag agrees {agree}/{len(truth)}, flags missed {missed}")


if __name__ == "__main__":
    main()
