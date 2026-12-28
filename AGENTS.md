# Agent Context: Precision Scorer

Main file for AI agents working on this codebase.

## Project Goal
Build a cross-platform (Windows/Linux) desktop application for automated scoring of paper shooting targets using computer vision.

## Tech Stack
*   **Language**: Rust 2021
*   **OS**: Windows (primary), Linux (target)
*   **GUI**: egui / eframe
*   **Camera**: nokhwa
*   **Image Processing**: image, imageproc

## Commands
*   **Run**: `cargo run`
*   **Check**: `cargo check` (fast compile check)
*   **Build**: `cargo build`
*   **Build Release**: `cargo build --release`
*   **Test**: `cargo test`
*   **Format**: `cargo fmt`
*   **Lint**: `cargo clippy`

## Architecture

### 1. Presentation Layer (`src/main.rs`)
*   Entry point, UI loop (`update`), state management.
*   **Framework**: `eframe` (egui).
*   **Responsibility**:
    *   Render the UI (Sidebars, Image Viewer, Overlays).
    *   Manage application state (`MyApp` struct).
    *   Handle user input (sliders, buttons, mode switching).
    *   Coordinate between Camera, Processor, and Scorer.

### 2. Input Layer (`src/camera.rs`)
*   **Library**: `nokhwa`.
*   **Design**:
    *   Runs in a separate thread (`CameraWorker`).
    *   Communicates via `mpsc::channel` to prevent UI freezing.
    *   Handles camera initialization, resolution fallback, and frame polling.
    *   Raw frames are converted to `image::RgbImage` before sending.

### 3. Logic Layer (`src/processor.rs`)
*   **Processor**:
    *   Stateless image analysis.
    *   Uses `imageproc` for grayscale conversion, thresholding, and contour detection.
    *   Returns `DetectionResult` (list of holes and target center).
*   **Scorer**:
    *   Stateful tracking.
    *   Maintains `known_holes` to implement differential scoring (ignoring pre-existing holes).
    *   Calculates scores (currently dummy logic `+10`).

## Guidelines
*   **UI Performance**: The `update` loop runs every frame (vsync). Don't block it.
*   **State**: Persist widget state in the `MyApp` struct.
*   **Cross-Platform**: Keep Windows (MSVC) compatibility in mind.
*   **Style**: Standard Rust (`rustfmt`).
*   **Error Handling**: Use `Result` and `Option` extensively. Avoid `unwrap()` in the main loop/UI threads.
*   **Concurrency**: Camera I/O MUST be off the main thread.
*   **Performance**: Avoid heavy image cloning in the `update` loop if possible (e.g., utilize "Lazy Reprocessing" for static images).

*   **Robustness**: Handle camera disconnections and invalid image files gracefully.
*   **User Feedback**: Show in the UI what is happening (e.g., "Waiting for camera...", overlays).

## Current Status
*   Basic detection (contours) and differential scoring (new vs old holes) work.
*   Live feed and static images are supported.
*   UI controls exist for thresholds and radius.

## Common Tasks
*   **Adding Dependencies**: Check `Cargo.toml`.

## Agent skills

### Issue tracker

Issues and specs live in GitHub Issues (`AdelinaLuna/precision-scorer`). External PRs are not a triage surface. See `docs/agents/issue-tracker.md`.

### Triage labels

Default labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
