# Precision Scorer

Desktop app to score precision shooting targets from a photo or a webcam, using computer vision.

`main` holds no application code. It holds this overview and the shared agent setup. The app was tried three times, independently, on three branches. Each branch is named after the AI model used for it and has its own README.

## Knowledge base

Decisions, domain facts and research are indexed in [docs/INDEX.md](docs/INDEX.md). New work happens on the [`dev`](../../tree/dev) branch.

## The three experiments

| | [`claude-opus-45`](../../tree/claude-opus-45) | [`gemini-3-pro`](../../tree/gemini-3-pro) | [`claude-sonnet-45`](../../tree/claude-sonnet-45) |
|---|---|---|---|
| **What it is** | Python app | Rust app | Design documents, no code |
| **Stack** | PyQt6, OpenCV | egui/eframe, imageproc, nokhwa | Planned: Python, PyQt6, OpenCV |
| **Input** | Image file, camera snapshot | Image file, live camera | - |
| **Finding the target** | Automatic (Hough circles) or two clicks | Assumes the image centre; scale set by a slider | Designed: Hough circles with manual fallback |
| **Finding holes** | Blob detection | Darkness threshold and contours | Designed: multi-stage pipeline |
| **Scoring** | Whole ring values, 10.9 for the inner X ring | Decimal, simplified linear formula | Designed: ISSF decimal |
| **Old holes** | Not handled | Skips holes already counted in the session | Designed: colour filter and frame differencing |
| **Targets** | JSON files: 50 m Air Rifle (Brazil RS, default), ISSF 50 m Rifle, ISSF 10 m Air Rifle | 50 m rifle target, hard-coded | 50 m Air Rifle |

## Things to know

- None of the code branches has automated tests.
- `claude-opus-45` runs (tried 2026-12-28, Python 3.14, synthetic target only, no camera). With manual calibration it found and scored 5 of 5 holes correctly. With automatic calibration it locked onto the wrong ring, missed one hole and under-scored two.
- `gemini-3-pro` has not been run.
- `claude-opus-45`: its README advertises ISSF decimal scoring, but the code gives whole ring values.
- `gemini-3-pro`: the YOLO model files (Git LFS) and `src/yolo-test/` are an experiment. The app does not use them.
- `claude-sonnet-45`: the most useful part is `docs/ARCHITECTURE.md`.

## Trying a branch

```bash
# Python app
git switch claude-opus-45
python3 -m venv venv && . venv/bin/activate
pip install -r requirements.txt
python main.py

# Rust app (needs Rust, and git-lfs for the model files)
git switch gemini-3-pro
cargo run --release
```

## Working on this repo

Agent instructions are in `AGENTS.md`; `CLAUDE.md` and `GEMINI.md` point to it. Each branch has its own `AGENTS.md`. Bring changes from `main` into a branch with a merge, not a rebase.
