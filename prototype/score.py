"""Throwaway test: can frame differencing score one shot at a time? Not the app.

    python score.py VIDEO_OR_FOLDER [--out DIR] [--points x,y x,y x,y x,y] [--manual 10,9,8]

The first picture must show the clean target. A folder holds one picture per state
(clean, after shot 1, after shot 2, ...), read in name order.
"""

import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

BLACK_MM = 112.4
RINGS_MM = [(10, 10.4)] + [(9 - i, 26.4 + 16 * i) for i in range(9)]  # (value, diameter)
PELLET_MM = 4.5
PX_MM = 6
SIZE = int(170 * PX_MM)  # rectified picture: 170 mm square, centre = target centre
CENTRE = SIZE / 2
PELLET_PX = np.pi * (PELLET_MM / 2 * PX_MM) ** 2
NEAR_LINE_MM = 0.5  # flags about 1 shot in 8
MIN_DIFF = 30  # grey levels
MOTION = 2.0  # mean grey-level change between frames that counts as movement
SETTLE_FRAMES = 15

REASONS = {
    "near_line": "Near a ring line / Perto da linha de um anel",
    "overlap": "Overlapping hole / Furos sobrepostos",
    "poor_picture": "Poor picture / Imagem ruim",
}


def homography(points):
    """points: top, right, bottom, left edge of the black circle, in picture pixels."""
    # shortcut: corrects angle and stretch only, not CRT tube curvature.
    # Fit all rings plus radial terms if recorded shots show position errors.
    r = BLACK_MM / 2 * PX_MM
    dst = [(CENTRE, CENTRE - r), (CENTRE + r, CENTRE), (CENTRE, CENTRE + r), (CENTRE - r, CENTRE)]
    return cv2.getPerspectiveTransform(np.float32(points), np.float32(dst))


def rectify(frame, h):
    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if frame.ndim == 3 else frame
    return cv2.GaussianBlur(cv2.warpPerspective(grey, h, (SIZE, SIZE)), (5, 5), 0)


def align(img, ref):
    """Undo small camera shake. Returns (aligned image, succeeded)."""
    warp = np.eye(2, 3, dtype=np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 50, 1e-5)
    try:
        _, warp = cv2.findTransformECC(ref, img, warp, cv2.MOTION_EUCLIDEAN, criteria, None, 5)
    except cv2.error:
        return img, False
    flags = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
    return cv2.warpAffine(img, warp, (SIZE, SIZE), flags=flags, borderMode=cv2.BORDER_REPLICATE), True


def new_hole(ref, img):
    """Return (x_mm, y_mm, area ratio to one pellet, number of candidates) or None."""
    delta = img.astype(np.int16) - ref
    delta = np.abs(delta - int(np.median(delta))).astype(np.uint8)  # ignore brightness drift
    mask = (delta > MIN_DIFF).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    blobs = [c for c in contours if 0.15 * PELLET_PX < cv2.contourArea(c) < 4 * PELLET_PX]
    if not blobs:
        return None
    blob = max(blobs, key=cv2.contourArea)
    (x, y), _ = cv2.minEnclosingCircle(blob)
    return ((x - CENTRE) / PX_MM, (y - CENTRE) / PX_MM, cv2.contourArea(blob) / PELLET_PX, len(blobs))


def score(x_mm, y_mm, area_ratio=1.0, candidates=1, aligned=True):
    """Return (ring value, confidence 0..1, reason keys)."""
    edge = np.hypot(x_mm, y_mm) - PELLET_MM / 2  # a hole touching a line gets the higher value
    value = next((v for v, d in RINGS_MM if edge <= d / 2), 0)
    margin = min(abs(edge - d / 2) for _, d in RINGS_MM)
    reasons = []
    if margin < NEAR_LINE_MM:
        reasons.append("near_line")
    if area_ratio < 0.7 or area_ratio > 1.6:
        reasons.append("overlap")
    if candidates > 1 or not aligned:
        reasons.append("poor_picture")
    # Uncalibrated: only meaningful after comparing with manually scored shots.
    confidence = min(1.0, margin / 1.0) * min(1.0, area_ratio, 1 / area_ratio) / candidates
    return value, round(float(confidence if aligned else confidence / 2), 2), reasons


def states(source):
    """Yield one still picture per target state."""
    source = Path(source)
    if source.is_dir():
        for f in sorted(source.iterdir()):
            img = cv2.imread(str(f))
            if img is not None:
                yield img
        return
    video = cv2.VideoCapture(str(source))
    previous, still = None, []
    while True:
        ok, frame = video.read()
        if not ok:
            break
        grey = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (5, 5), 0)
        if previous is not None and cv2.absdiff(grey, previous).mean() > MOTION:
            still = []
        previous = grey
        still.append(frame)
        if len(still) == SETTLE_FRAMES:  # median removes flicker and rolling bands
            yield np.median(np.stack(still), axis=0).astype(np.uint8)
            still = []


def run(pictures, h, out=None):
    """pictures: iterator of still pictures, the first one clean. Returns shot dicts."""
    ref = rectify(next(pictures), h)
    shots = []
    for picture in pictures:
        img, aligned = align(rectify(picture, h), ref)
        hole = new_hole(ref, img)
        if hole is None:
            continue
        x, y, area, candidates = hole
        value, confidence, reasons = score(x, y, area, candidates, aligned)
        shots.append({"shot": len(shots) + 1, "score": value, "x_mm": round(float(x), 2),
                      "y_mm": round(float(y), 2), "confidence": confidence, "reasons": reasons})
        ref = img
        if out:
            view = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
            for _, d in RINGS_MM:  # drawn rings must sit on the printed ones
                cv2.circle(view, (int(CENTRE), int(CENTRE)), int(d / 2 * PX_MM), (0, 160, 0), 1)
            at = (int(CENTRE + x * PX_MM), int(CENTRE + y * PX_MM))
            cv2.circle(view, at, int(PELLET_MM / 2 * PX_MM), (0, 0, 255), 2)
            cv2.imwrite(str(out / f"shot{len(shots):02d}.png"), view)
    return shots


def click_points(picture):
    points = []
    name = "Click TOP, RIGHT, BOTTOM, LEFT edge of the black circle (Esc quits)"
    cv2.namedWindow(name, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(name, lambda e, x, y, *_: e == cv2.EVENT_LBUTTONDOWN and points.append((x, y)))
    while len(points) < 4:
        view = picture.copy()
        for p in points:
            cv2.circle(view, p, 6, (0, 255, 255), 2)
        cv2.imshow(name, view)
        if cv2.waitKey(30) == 27:
            raise SystemExit("cancelled")
    cv2.destroyAllWindows()
    return points


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--out", default="out", type=Path)
    ap.add_argument("--points", nargs=4, help="x,y of top right bottom left; skips clicking")
    ap.add_argument("--manual", help="manually scored values in shot order, comma separated")
    args = ap.parse_args()

    pictures = states(args.source)
    first = next(pictures, None)
    if first is None:
        raise SystemExit(f"no still picture found in {args.source}")
    points = [tuple(map(float, p.split(","))) for p in args.points] if args.points else click_points(first)
    print("points:", " ".join(f"{int(x)},{int(y)}" for x, y in points))

    args.out.mkdir(parents=True, exist_ok=True)
    shots = run(iter([first, *pictures]), homography(points), args.out)
    with open(args.out / "shots.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, ["shot", "score", "x_mm", "y_mm", "confidence", "reasons"])
        writer.writeheader()
        writer.writerows({**s, "reasons": ";".join(s["reasons"])} for s in shots)
    for s in shots:
        flag = "  CHECK: " + "; ".join(REASONS[r] for r in s["reasons"]) if s["reasons"] else ""
        print(f"shot {s['shot']}: {s['score']}{flag}")
    print(f"total: {sum(s['score'] for s in shots)} (preliminary)")

    if args.manual:
        manual = [int(v) for v in args.manual.split(",")]
        # Compared in order: one missed shot shifts all later ones, so check the count first.
        same = sum(s["score"] == m for s, m in zip(shots, manual))
        unflagged_wrong = sum(s["score"] != m and not s["reasons"] for s, m in zip(shots, manual))
        print(f"found {len(shots)} of {len(manual)} shots; {same} values match; "
              f"{unflagged_wrong} wrong without a flag; {sum(bool(s['reasons']) for s in shots)} flagged")


if __name__ == "__main__":
    main()
