"""Self-check on synthetic pictures: python test_score.py
Proves the method works in principle, says nothing about a real TV picture."""

import tempfile
from pathlib import Path

import cv2
import numpy as np

import score as s

W, H = 800, 600
# Card plane (the rectified grid) seen at an angle and stretched, like a camera off to one side.
CORNERS = np.float32([(0, 0), (s.SIZE, 0), (s.SIZE, s.SIZE), (0, s.SIZE)])
SEEN = np.float32([(150, 40), (690, 70), (650, 560), (120, 520)])
VIEW = cv2.getPerspectiveTransform(CORNERS, SEEN)
rng = np.random.default_rng(1)


def card():
    img = np.full((s.SIZE, s.SIZE), 200, np.uint8)
    c = (int(s.CENTRE), int(s.CENTRE))
    cv2.circle(img, c, int(s.BLACK_MM / 2 * s.PX_MM), 60, -1)
    for _, d in s.RINGS_MM:
        cv2.circle(img, c, int(d / 2 * s.PX_MM), 170 if d < s.BLACK_MM else 90, 2)
    return img


def pierce(img, x_mm, y_mm):
    at = (round(s.CENTRE + x_mm * s.PX_MM), round(s.CENTRE + y_mm * s.PX_MM))
    cv2.circle(img, at, round(s.PELLET_MM / 2 * s.PX_MM), 5 if np.hypot(x_mm, y_mm) < 54 else 20, -1)


def seen(img, shift=0):
    """Camera picture: angle, scan lines, noise, small shake."""
    out = cv2.warpPerspective(img, VIEW, (W, H), borderValue=200).astype(np.int16)
    out[::2] -= 8
    out += rng.integers(-4, 5, out.shape, dtype=np.int16)
    out = np.roll(out, shift, axis=1).clip(0, 255).astype(np.uint8)
    return cv2.cvtColor(out, cv2.COLOR_GRAY2BGR)


def edge_points():
    r = s.BLACK_MM / 2 * s.PX_MM
    c = s.CENTRE
    pts = np.float32([(c, c - r), (c + r, c), (c, c + r), (c - r, c)]).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(pts, VIEW).reshape(-1, 2)


def test_rule():
    assert s.score(7.4, 0)[0] == 10 and s.score(7.5, 0)[0] == 9
    assert s.score(15.4, 0)[0] == 9 and s.score(79.6, 0)[0] == 0
    assert "near_line" in s.score(7.4, 0)[2] and not s.score(3, 0)[2]


def test_shots():
    holes = [(1, 1), (-18, 6), (9, -30), (-33, -22), (0, 45)]
    img = card()
    pictures = [seen(img)]
    for i, (x, y) in enumerate(holes):
        pierce(img, x, y)
        pictures.append(seen(img, shift=i % 3))
        pictures.append(seen(img))  # same state again must not count twice
    shots = s.run(iter(pictures), s.homography(edge_points()))
    assert len(shots) == len(holes), shots
    for shot, (x, y) in zip(shots, holes):
        assert shot["score"] == s.score(x, y)[0], (shot, x, y)
        assert np.hypot(shot["x_mm"] - x, shot["y_mm"] - y) < 0.6, (shot, x, y)

    # A second pellet half over the first is found and flagged.
    pierce(img, -15.5, 6)
    after = s.run(iter([pictures[-1], seen(img)]), s.homography(edge_points()))
    assert len(after) == 1 and "overlap" in after[0]["reasons"], after


def test_video():
    img = card()
    with tempfile.TemporaryDirectory() as d:
        path = str(Path(d) / "series.avi")
        video = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), 30, (W, H))
        for _ in range(20):
            video.write(seen(img))
        for x, y in [(2, -3), (20, 20)]:
            for i in range(4):  # something moving in front of the screen
                frame = seen(img)
                cv2.rectangle(frame, (i * 150, 200), (i * 150 + 200, 500), (90, 90, 90), -1)
                video.write(frame)
            pierce(img, x, y)
            for _ in range(20):
                video.write(seen(img))
        video.release()
        shots = s.run(s.states(path), s.homography(edge_points()))
    assert [sh["score"] for sh in shots] == [10, 7], shots


if __name__ == "__main__":
    test_rule()
    test_shots()
    test_video()
    print("ok")
