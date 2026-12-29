# PROTOTYPE: YOLO + Rust/egui

Throwaway. Two questions, asked on 2026-12-29 without looking at earlier attempts:

1. **Is YOLO viable for finding the hole?** Yes, for one shot at a time. See the results below.
2. **Can a Rust/egui app run it?** Yes, on Windows and Linux, without Python or a graphics card.

## Run

Needs [Rust](https://rustup.rs) and a C compiler (`sudo apt install gcc` on Ubuntu).

```bash
./package.sh             # fetches ONNX Runtime, makes target/linux and target/windows
./package.sh linux       # only one of them
```

Each of the two folders runs on its own: copy the whole folder and start the program in it. For the Windows one, built from Linux, first run `rustup target add x86_64-pc-windows-gnu` and `sudo apt install gcc-mingw-w64-x86-64`.

After `./package.sh linux` this also works:

```bash
cargo run                          # the one-shot test photos, with the expected scores
cargo run -- <folder>              # your own .jpg files
cargo run -- --check [<folder>]    # no window: print every reading
```

Up and down keys change photo. Green is clean, amber means check the card. Cyan lines are the fitted rings: **if they do not sit on the printed ones, do not trust the score.** The time per photo is at the bottom right.

If the window vanishes under WSL, the WSL display server has probably crashed (it did once here). Use the Windows program.

## Test new photos

1. Make a folder of `.jpg` files. HEIC does not open: convert it, or set the phone to save JPG. Photos stored sideways are turned upright.
2. To compare with known scores, add a `README.md` to the folder with rows like those in `../testdata/one-shot/README.md`: `` | `name.jpg` | card | score | note | ``. A note with "flag" or "review" in it means a flag is expected.
3. Run the program on the folder, with or without `--check`.

The first hole listed is the surest one. The app takes that as the shot, which is only right for a card with **one** hole. For more, look at the full list that `--check` prints.

Remove location data before adding photos to this public repository.

## Test a video

The app does not open video. Turn it into pictures first, one per second:

```bash
mkdir frames && ffmpeg -i video.mp4 -vf fps=1 -q:v 2 frames/%05d.jpg
cargo run -- --check frames
```

This shows, for each second, which holes are seen and how steady they are. It does not yet detect "a new shot": that is the clean-card step of the [camera feed plan](../../docs/decision-log.md#camera-feed-plan-2026-12-29). The window keeps every picture in memory, so use short videos there, or `--check`.

Tried on a made-up video of three edited photos of one card. **A pale mark at the lower edge of the card was read as a hole worth 3 in every frame, and in 4 of 9 as the surest one.** Without the clean-card step such marks spoil a series.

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
- **Windows and Linux** give the same 26 of 32.
- **Speed:** on an Intel Core Ultra 9 386H, without the graphics card, 0.08 to 0.4 s per photo depending on what else was running, including shrinking the photo. The model alone takes about 0.04 s on 4 threads.
- **Old processors:** a test photo was read correctly on an emulated Pentium T4400 type, Core 2 and 2011 Core i. Real speed, and the window on old graphics, are not measured.

## Lessons

Picture size and a second, zoomed-in look, measured in Python on the same 32 photos:

| Set-up | Real hole is the surest | Typical error, card / TV | Time per photo, 4 threads |
|---|---|---|---|
| 640 px, one look | 30 | 0.22 / 0.83 mm | 19 ms |
| 640 px, then zoomed in | 32 | 0.20 / 0.58 mm | 38 ms |
| **960 px, one look (used)** | **32** | **0.21 / 0.58 mm** | **39 ms** |
| 960 px, then zoomed in | 25 | 0.16 / 0.64 mm | 78 ms |

- **If 960 px is too slow on a feed,** try the 640 px model on the zoomed-in part only. The camera stands still, so the first look is needed only now and then, which halves the time. Not tried; train that model with `train.py 640`.
- **Two looks at 640 px cost as much as one at 960 px,** so for single photos there is nothing to gain.
- **Zooming in with the 960 px model does not work:** it makes holes bigger than any it was trained on, and it misses them.
- **Do not label what cannot be seen.** The first drawn cards had black holes on black ink; labelling those teaches the model to invent holes.
- **Teach it the 9 ring, not just the black disc.** The centre from the disc was 2 to 5 mm off, from the 9 ring 0.2 to 0.6 mm.
- **Shrink large photos by averaging,** not by skipping pixels.
- **The exported model returns about 19,000 raw candidates.** The app must drop weak ones and duplicates itself.
- **Judge the app, not only the Python scripts.** They shrink pictures slightly differently, and on the 74-6 photo that decides whether the rings are found.
- **ONNX Runtime:** the build that `ort` downloads by itself needs AVX2 and crashes on older processors, so `package.sh` fetches Microsoft's. Load it by its full path: Windows has a copy of its own, possibly an older one.
- **Linux:** a program built on a new Linux does not start on an older one (built here it needs glibc 2.43). Build on the oldest version it must run on.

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
