"""PROTOTYPE: train on the synthetic cards and write ../model.onnx. Needs an NVIDIA GPU.

    python cards.py 6000 && python train.py 960
"""
import shutil
import sys
from pathlib import Path

from ultralytics import YOLO

HERE = Path(__file__).parent

if __name__ == "__main__":
    size = int(sys.argv[1])
    model = YOLO("yolo26n.pt")
    model.train(data=HERE / "data/data.yaml", imgsz=size, batch=48 * 640**2 // size**2, epochs=12, close_mosaic=4, workers=6,
                degrees=5, fliplr=0, project=str(HERE / "runs"), name=f"n{size}", exist_ok=True, plots=False)
    best = YOLO(HERE / f"runs/n{size}/weights/best.pt")
    shutil.copy(best.export(format="onnx", imgsz=size, device="cpu"), HERE.parent / "model.onnx")
