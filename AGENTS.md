# Agent Instructions

Main file for AI coding assistants working on this project.

## Project Overview

**Precision Shooting Scorer** scores precision shooting targets from static images or a webcam feed, for competition (pristine targets) and practice (reused targets with old holes).

The project is at the design stage: `src/` is still to be implemented.

## Tech Stack

Python 3.8+, OpenCV, NumPy, PyQt6, Pillow. Python was chosen over Rust for faster development and library maturity.

## Context Files

- `README.md` - Project overview, setup, planned structure
- `docs/ARCHITECTURE.md` - Architecture and algorithms; read before designing or implementing
- `targets/issf_50m_rifle.json` - Target specifications (if present)
- `examples/` - Sample images (if present)

## Key Decisions

- Multi-stage hole detection pipeline
- Manual calibration (click center, then outer edge) is the fallback when automatic detection fails
- Target specifications are JSON files
- Separate detection, scoring and UI

## Working Practices

- Follow the phased approach in `docs/ARCHITECTURE.md`; do not contradict it without good reason
- Write tests alongside code, including ISSF decimal scoring rules
- Verify scoring rules against official ISSF documentation
- Cache processed images; reprocess only on parameter changes

## Needs Human Validation

- Test with actual target images
- Verify scoring accuracy against known targets
- Check webcam on real hardware
- Check cross-platform compatibility

## History

Past agent conversations and the collaboration guide: `docs/agent-log/`.

## Agent skills

### Issue tracker

Issues and specs live in GitHub Issues (`AdelinaLuna/precision-scorer`). External PRs are not a triage surface. See `docs/agents/issue-tracker.md`.

### Triage labels

Default labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
