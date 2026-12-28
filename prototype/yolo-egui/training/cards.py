"""PROTOTYPE: draw synthetic cards to train on. Classes: 0 hole, 1 the black disc, 2 the 9 ring (centre and scale).

    python cards.py 6000
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

S = 8  # px per mm while drawing
W = 200 * S  # canvas: 200 mm square around the target centre
C = W // 2
OUT = Path(__file__).parent / "data"
SIZE = 960


def smooth(rng, n, amp, k):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return sum(rng.normal(0, amp / (i + 1)) * np.cos((i + 1) * a + rng.uniform(0, 7)) for i in range(k))


def blob(rng, r, amp, k=6):
    n = 72
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    q = r * (1 + smooth(rng, n, amp, k))
    return np.c_[q * np.cos(a), q * np.sin(a)]


def poly(img, pts, color):
    cv2.fillPoly(img, [np.round(pts * 16).astype(np.int32)], color, cv2.LINE_AA, 4)


def hole(img, rng, x, y, tv, ink):
    """x, y in canvas px."""
    r = rng.uniform(1.8, 2.5) * S
    c = np.array([x, y])
    kind = rng.choice(3, p=[.75, .15, .1] if tv else [.4, .3, .3])
    if ink < 45 and np.hypot(x - C, y - C) < 57 * S and kind == 0 and rng.random() < .5:
        kind = 1 + rng.integers(2)
    core = [rng.uniform(0, 35), rng.uniform(20, 90), rng.uniform(170, 255)][kind]
    tone = np.array([core * rng.uniform(.6, 1), core * rng.uniform(.75, 1), core])
    torn = rng.uniform(110, 245)
    if rng.random() < (.5 if tv else .85) or (ink < 60 and kind < 2):  # torn rim, paper fibre is lighter than ink
        o = rng.normal(0, .25 * r, 2)
        poly(img, c + o + blob(rng, r * rng.uniform(1.02, 1.4), .12), (torn * .95, torn * .97, torn))
        for _ in range(rng.integers(0, 12)):
            a, l = rng.uniform(0, 7), r * rng.uniform(1.2, 2.3)
            d = np.array([np.cos(a), np.sin(a)])
            n = np.array([-d[1], d[0]]) * r * rng.uniform(.05, .25)
            poly(img, np.array([c + n, c - n, c + d * l]), (torn, torn, torn))
    poly(img, c + blob(rng, r * rng.uniform(.75, 1.05), .08), tuple(tone))


def card(rng, tv):
    paper = rng.uniform(170, 250) * np.array([rng.uniform(.75, 1), rng.uniform(.9, 1), 1])
    ink = rng.uniform(15, 100 if tv else 60)
    img = np.empty((W, W, 3), np.uint8)
    img[:] = paper
    line = rng.uniform(150, 250)
    t = max(1, round(rng.uniform(.2, .7 if tv else .45) * S))
    cv2.circle(img, (C, C), round(56.2 * S), (ink, ink * .97, ink * .95), -1, cv2.LINE_AA)
    for d in (5, 10.4, 26.4, 42.4, 58.4, 74.4, 90.4, 106.4, 122.4, 138.4, 154.4, 170.4):
        if d == 5 and rng.random() < .2:
            continue
        v = line if d < 112 else rng.uniform(40, 120)
        cv2.circle(img, (C, C), round(d / 2 * S), (v, v, v), t if d < 112 else max(1, t // 2), cv2.LINE_AA)
    fs, th = rng.uniform(.8, 1.3), int(rng.integers(2, 4))
    for v in range(1, 9):
        r = (61.2 - 8 * (v - 3) - 4) * S if v != 3 else 59.2 * S
        col = line if v > 3 else 50
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            (w, h), _ = cv2.getTextSize(str(v), 0, fs, th)
            cv2.putText(img, str(v), (int(C + dx * r - w / 2), int(C + dy * r + h / 2)), 0, fs, (col,) * 3, th, cv2.LINE_AA)
    # handwriting in a corner
    a, b = rng.choice([-1, 1], 2)
    p = np.cumsum(np.r_[[[C + a * 68 * S, C + b * 66 * S]], rng.normal(0, 3 * S, (rng.integers(4, 12), 2))], 0)
    cv2.polylines(img, [p.astype(np.int32)], False, tuple(rng.uniform(0, 160, 3)), int(rng.integers(3, 9)), cv2.LINE_AA)
    return img, ink


def make(job):
    split, i = job
    rng = np.random.default_rng([i, split == "val"])
    cv2.setNumThreads(1)
    tv = rng.random() < .55
    img, ink = card(rng, tv)
    n = int(rng.choice([0, 1, 2, 3, 5, 8], p=[.2, .4, .12, .12, .1, .06]))
    spread = rng.uniform(4, 40)
    holes = []
    for _ in range(n):
        p = np.clip(rng.normal(0, spread, 2), -78, 78) * S + C
        hole(img, rng, *p, tv, ink)
        holes.append(p)
    # Place the card on a background. Marks on the board are drawn but not labelled.
    H = int(SIZE * rng.uniform(.66, 1))
    bg = np.full((H, SIZE, 3), rng.uniform(20, 240, 3) if rng.random() < .6 else (rng.uniform(150, 240),) * 3, np.float32)
    bg += cv2.resize(rng.normal(0, rng.uniform(2, 25), (H // 40, SIZE // 40, 3)).astype(np.float32), (SIZE, H), interpolation=cv2.INTER_CUBIC)
    for _ in range(rng.integers(0, 5)):
        v = rng.uniform(0, 255)
        poly(bg, rng.uniform(0, [SIZE, H]) + blob(rng, rng.uniform(5, 60), .2), (v, v, v))
    half = rng.uniform(70, 98) * S
    src = np.float32([[C - half, C - half], [C + half, C - half], [C + half, C + half], [C - half, C + half]])
    side = H * rng.uniform(.5, 1.5)
    q = (src - C) / half * side / 2 * [rng.uniform(.8, 1.25), 1]
    a = np.radians(rng.normal(0, 8))
    q = q @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    q += rng.normal(0, .02 * side, (4, 2)) + [SIZE / 2 + rng.normal(0, .08 * SIZE), H / 2 + rng.normal(0, .06 * H)]
    M = cv2.getPerspectiveTransform(src, q.astype(np.float32))
    k = side / (2 * half)
    if k < 1:  # avoid aliasing thin rings
        img = cv2.GaussianBlur(img, (0, 0), .45 / k)
    warped = cv2.warpPerspective(img, M, (SIZE, H))
    m = np.zeros((H, SIZE), np.uint8)
    cv2.fillConvexPoly(m, np.round(q).astype(np.int32), 255, cv2.LINE_AA)
    m = m[..., None] / 255.
    img = (bg * (1 - m) + warped * m).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:SIZE].astype(np.float32)
    if not tv and rng.random() < .35:  # a finger
        p = np.array([rng.choice([0, SIZE]), rng.uniform(.3, 1) * H]); l = rng.uniform(.15, .45) * SIZE
        e = p + [np.sign(SIZE / 2 - p[0]) * l, rng.normal(0, 40)]
        cv2.line(img, tuple(map(int, p)), tuple(map(int, e)), tuple(np.array([120, 150, 215]) * rng.uniform(.5, 1.1)), int(rng.uniform(50, 110)), cv2.LINE_AA)
        finger = (p, e)
    else:
        finger = None
    if rng.random() < .5:  # shadow edge
        a = rng.uniform(0, 7)
        d = np.cos(a) * (xx - SIZE * rng.uniform(.2, .8)) + np.sin(a) * (yy - H * rng.uniform(.2, .8))
        img *= (1 - rng.uniform(.1, .6) / (1 + np.exp(-d / rng.uniform(3, 200))))[..., None]
    img = cv2.GaussianBlur(img, (0, 0), rng.uniform(.3, 1.8 if tv else 1.3))
    if tv:
        img = img * rng.uniform(.4, 1) + rng.uniform(0, 70)
        img *= np.array([rng.uniform(.9, 1.25), rng.uniform(.65, 1.), rng.uniform(.8, 1.05)])
        if rng.random() < .6:  # the camera's edge ringing
            img += rng.uniform(.3, 1.8) * (img - cv2.GaussianBlur(img, (0, 0), rng.uniform(1, 3)))
        ang = np.radians(rng.normal(90, 6))
        f = 2 * np.pi / rng.uniform(2.1, 6)
        wave = np.sin(f * (np.cos(ang) * xx + np.sin(ang) * yy) + rng.uniform(0, 3) * np.sin(xx / rng.uniform(80, 400)))
        img *= (1 + rng.uniform(0, .22) * wave)[..., None]
        if rng.random() < .35:  # rolling band
            y0, h = rng.uniform(.0, 1) * H, rng.uniform(30, 200)
            slope = rng.normal(0, .08)
            d = yy + slope * xx - y0
            band = 1 / (1 + np.exp(np.clip(-d / 6, -50, 50))) / (1 + np.exp(np.clip((d - h) / 6, -50, 50)))
            img *= 1 - band[..., None] * rng.uniform(.3, .85) * np.array([.6, .9, 1])
        if rng.random() < .6:  # the TV's frame
            g = rng.uniform(5, 60); w = int(rng.uniform(10, 90))
            cv2.rectangle(img, (0, 0), (SIZE, H), (g, g, g), 2 * w)
    img += rng.normal(0, rng.uniform(0, 7), img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    if rng.random() < .3:
        z = rng.uniform(.45, .9)
        img = cv2.resize(cv2.resize(img, None, fx=z, fy=z, interpolation=cv2.INTER_AREA), (SIZE, H))
    img = cv2.imdecode(cv2.imencode(".jpg", img, [1, int(rng.integers(45, 96))])[1], 1)

    def project(p):
        return cv2.perspectiveTransform(np.float32(p)[None], M)[0]

    rows = []
    for x, y in holes:
        o = np.arange(0, 6.28, .4)
        b = project(np.c_[x + 3 * S * np.cos(o), y + 3 * S * np.sin(o)])
        (cx, cy), (w, h) = project([[x, y]])[0], b.max(0) - b.min(0)
        if finger is not None:
            p, e = finger
            t = np.clip(np.dot([cx, cy] - p, e - p) / np.dot(e - p, e - p), 0, 1)
            if np.linalg.norm([cx, cy] - (p + t * (e - p))) < 60:
                continue
        if 0 < cx < SIZE and 0 < cy < H:
            rows.append((0, cx, cy, w, h))
    o = np.arange(0, 6.28, .05)
    b = project(np.c_[C + 56.2 * S * np.cos(o), C + 56.2 * S * np.sin(o)])
    lo, hi = np.clip(b.min(0), 0, [SIZE, H]), np.clip(b.max(0), 0, [SIZE, H])
    rows.append((1, *(lo + hi) / 2, *(hi - lo)))
    b = project(np.c_[C + 13.2 * S * np.cos(o), C + 13.2 * S * np.sin(o)])  # the 9 ring: gives centre and scale
    lo, hi = b.min(0), b.max(0)
    if (lo > 0).all() and hi[0] < SIZE and hi[1] < H:
        rows.append((2, *(lo + hi) / 2, *(hi - lo)))
    name = f"{i:05d}"
    cv2.imwrite(str(OUT / "images" / split / f"{name}.jpg"), img, [1, 92])
    (OUT / "labels" / split / f"{name}.txt").write_text("".join(
        f"{c} {x / SIZE:.6f} {y / H:.6f} {w / SIZE:.6f} {h / H:.6f}\n" for c, x, y, w, h in rows))


if __name__ == "__main__":
    n = int(sys.argv[1])
    for d in ("images", "labels"):
        for s in ("train", "val"):
            (OUT / d / s).mkdir(parents=True, exist_ok=True)
    (OUT / "data.yaml").write_text(f"path: {OUT}\ntrain: images/train\nval: images/val\nnames: {{0: hole, 1: target, 2: nine}}\n")
    with Pool(12) as p:
        list(p.imap_unordered(make, [("train", i) for i in range(n)] + [("val", i) for i in range(n // 15)], 8))
