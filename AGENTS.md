# Agent Instructions

Main file for AI coding assistants working on this project.

## Project Overview

**Precision Shooting Scorer** is a PyQt6 desktop application for automatically scoring shooting targets using computer vision (OpenCV). The main challenge is reliable hole detection in varying image conditions.

## Tech Stack

- **Python 3.10+**
- **PyQt6** - GUI framework
- **OpenCV (cv2)** - Image processing and detection
- **NumPy** - Array operations

## Data Flow

```
main.py → src/gui.py → src/detection.py → src/scoring.py
                    ↘ src/preprocessing.py
                    ↘ src/config.py (loads targets/*.json)
```

## Key Files

| File | Purpose |
|------|---------|
| `main.py` | Entry point |
| `src/gui.py` | All GUI components, threading, calibration |
| `src/detection.py` | Target and hole detection algorithms |
| `src/scoring.py` | ISSF score calculation |
| `src/config.py` | Target config loading |
| `targets/*.json` | Target specifications |

## Key Areas

### Detection (`src/detection.py`)
- Uses `SimpleBlobDetector` with strict filters
- Manual calibration overrides auto-detection
- Detection is masked to calibrated area only
- Tuning parameters live in `find_holes_adaptive()`

### GUI (`src/gui.py`)
- `ClickableImageLabel` handles coordinate conversion for calibration clicks
- `ProcessingThread` runs detection in background
- Status bar shows mode (AUTO/MANUAL) and results
- FileTab handles image loading + manual calibration
- CameraTab handles webcam capture

## When Making Changes

1. **Test with multiple image types** - Paper targets AND monitor photos
2. **Preserve manual calibration** - It's the key fallback for difficult images
3. **Keep UI responsive** - Use QThread for processing

## Common Tasks

### Adding a New Target Type
1. Create JSON in `targets/` with ring diameters
2. Update `config.py` if needed

### Improving Detection
- Modify `find_holes_adaptive()` in `detection.py`
- Adjust SimpleBlobDetector parameters
- Consider adding AI-based detection

### UI Changes
- All in `src/gui.py`

## Commands

```bash
cd precision-scorer

# Run
.\venv\Scripts\activate
python main.py

# With venv, without activating
.\venv\Scripts\python.exe main.py
```

## Known Issues

1. **Monitor photos** - Low contrast causes detection problems
2. **False positives** - Ring lines sometimes detected as holes
3. **Calibration accuracy** - Manual calibration helps significantly
4. **Hole clusters** - May under-count

## Future Work

- Florence-2 or YOLOv8 as alternative (AI) detector
- User-adjustable detection sensitivity slider
- "Remove false positive" click mode
- Improve perspective correction for angled photos
- Session persistence and export

## Agent skills

### Issue tracker

Issues and specs live in GitHub Issues (`AdelinaLuna/precision-scorer`). External PRs are not a triage surface. See `docs/agents/issue-tracker.md`.

### Triage labels

Default labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
