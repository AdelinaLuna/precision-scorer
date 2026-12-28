"""PROTOTYPE: how far is the model's surest hole from the real one? Uses holes.json, centres marked by eye.

    python evaluate.py [weights]

Scores and flags are checked by the app instead: cargo run -- --check
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

HERE = Path(__file__).parent
PHOTOS = HERE.parents[1] / "testdata/one-shot"
SIZE = 960

model = YOLO(sys.argv[1] if len(sys.argv) > 1 else HERE / "weights.pt")
errors = {}
for file, mark in json.loads((HERE / "holes.json").read_text()).items():
    img = cv2.imread(str(PHOTOS / file))
    f = SIZE / max(img.shape[:2])
    img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR)
    boxes = model.predict(img, imgsz=SIZE, conf=0.25, classes=[0], verbose=False)[0].boxes
    error = np.inf
    if len(boxes):
        x, y = boxes.xywh[boxes.conf.argmax()][:2].tolist()
        error = np.hypot(x / f - mark["hole"][0], y / f - mark["hole"][1]) / mark["px_per_mm"]
    errors.setdefault("TV" if file.startswith("tv") else "paper", []).append(error)
    print(f"{file:66} {error:5.2f} mm, {len(boxes)} found")
for kind, e in errors.items():
    print(f"{kind}: surest is the real hole (within 2.25 mm) {sum(x < 2.25 for x in e)}/{len(e)}, median error {np.median(e):.2f} mm")
