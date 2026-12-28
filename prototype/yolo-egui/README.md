# PROTOTYPE: YOLO + Rust/egui

Throwaway. Two questions, asked on 2026-12-29 without looking at earlier attempts:

1. **Is YOLO viable for finding the hole?** Yes, for one shot at a time. See the results below.
2. **Can a Rust/egui app run it?** Yes. One program, no Python, no graphics card needed.

## Run

Needs [Rust](https://rustup.rs) and a C++ compiler (`sudo apt install g++` on Ubuntu; on Windows the Rust installer offers one). Only Linux (WSL) was tried.

```bash
cargo run                # the one-shot test photos, with the expected scores
cargo run -- <folder>    # your own .jpg files
cargo run -- --check     # no window: every reading beside the expected score
```

Up and down keys change photo. Green is clean, amber means check the card. Cyan lines are the fitted rings: **if they do not sit on the printed ones, do not trust the score.**

## How it works

1. A small YOLO model (YOLO26n, 2.4M parameters) finds holes and the 9 ring in the whole photo, shrunk to 960 px.
2. The 9 ring gives the centre and scale, so there is nothing to click. An ellipse is then fitted to each printed line.
3. The surest hole on the card is the shot. Its distance to each line gives the value.
4. It is flagged if it is within 1 mm of a line, the model is under 50 % sure, there is another candidate hole, or the rings cannot be found.

The model was trained only on 6,000 drawn cards (`training/cards.py`). No photo was used.

## Results on the 32 one-shot photos

| | Paper, 18 | TV, 14 |
|---|---|---|
| Surest detection is the real hole | 18 | 14 |
| Median position error | 0.21 mm | 0.58 mm |
| Right score in the app | 15 | 11 |
| Wrong score without a flag | 0 | 0 |

The first two rows come from `training/evaluate.py`, the last two from `cargo run -- --check`.

- **The 6 wrong scores are all flagged.** Three are within 0.4 mm of a line; in three the rings were not found (two half cards, and 74-6).
- **It flags too much:** 22 of 32, where the expected scores flag 16. 9 flags are needless, mostly "Possible second hole", and 3 are missed, all on photos it scored right. The target is about 1 in 8.
- **Unedited TV photos** (`testdata/tv-feed/`, three finished cards, 10 holes, judged by eye): all 10 found, one false mark on a card.
- **Many torn, touching holes on paper:** several missed or merged. Not usable for scoring a finished card.
- **Speed:** about 0.08 s per photo on an Intel Core Ultra 9 386H, without the graphics card. The model itself takes about 0.04 s on 4 threads. The range laptop is not measured.

## Limits

- The drawing script was written after looking at the test photos, was changed once after a first test, and the best of four set-ups was picked on these photos. Expect somewhat worse results on new pictures.
- The photos show few cards, and most are edited. There is no photo of a clean card, so false alarms on one are not tested.
- No webcam, no series, no comparison with the previous picture. Comparing pictures would remove most "Possible second hole" flags.

## Train again

```bash
cd training
pip install -r requirements.txt
python cards.py 6000 && python train.py 960    # about 20 minutes on an RTX 5090 laptop; replaces ../model.onnx
python evaluate.py                             # position error on the test photos
```

- `weights.pt` is the trained model in a form that can be trained further, for example on real recordings. `model.onnx` is the same model as the app uses it.
- `evaluate.py` tests `weights.pt`; give it another file to test that one. New training results land in `runs/n960/weights/best.pt`.
- `holes.json` holds the hole centres, marked by eye.
- `train.py` was checked with a short run on 150 cards. The model itself was made with an earlier version of the same script.

## Next: a camera feed

The plan is in the [decision log](../../docs/decision-log.md), under "Camera feed plan". Nothing of it is built.

## Licence

The model was trained with Ultralytics, so this folder is AGPL-3.0. That is fine for personal use; an app that ships it must be published under the same licence.
