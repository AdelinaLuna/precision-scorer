# A small YOLO model finds the hole, geometry scores it, in a Rust/egui app

Accepted, 2026-12-29. To be confirmed on recorded series (issue #2) before any accuracy claim.

## The question

A throwaway prototype was built to answer:

1. Is YOLO a viable way to find the hole a shot leaves, on the TV picture as well as on the card?
2. Can a Rust/egui desktop app run it, without Python and without a graphics card?

## The answer

Yes to both, for one shot at a time. The model was trained only on drawn cards, then tested on 32 one-shot photos (18 of cards, 14 of the TV):

- Its surest detection was the real hole in all 32, typically 0.21 mm off on cards and 0.58 mm on the TV.
- The app gave the right value for 26. The other 6 were all flagged, so no wrong score passed unnoticed.
- One photo takes about 0.08 s on a new laptop's processor.

Full numbers and limits: [decision log](../decision-log.md#yolo-and-rustegui-test-2026-12-29).

## Why

- **Finding the hole was the open problem.** Geometry already gave the right value when the position was known to within about 0.5 to 1 mm. This is the first method tried that reaches that on the TV picture.
- **It fails safely.** A needless flag is better than a missed one, and every wrong value came with a flag.
- **No clicks.** The model also finds the 9 ring, which gives the centre and scale for fitting the printed rings.
- **No labelled photos were needed** to get this far, and real recordings can improve the model later.
- **One program to install,** with the model inside it, suits a range laptop better than a Python set-up.

## Considered options

- **Small vision-language models** (Qwen3.5, LFM2-VL, SmolVLM2): positions typically 2 to 4 mm off or invented holes, and seconds to minutes per picture. Rejected.
- **Frame differencing alone:** found 8 of 8 simulated shots, but flagged all of them, and its clean card was made from the same photos. Not rejected as a helper: comparing with the previous picture is how a new shot is told from old marks.
- **Python, OpenCV and PySide6** (suggested by the [research](../research/live-target-scoring/report.md)): not prototyped as an app. Nothing found so far needs it. Training the model still uses Python.
- **YOLO-like models under Apache-2.0** (YOLOX, D-FINE): not tried. They remain the way out if AGPL ever becomes a problem.

## Consequences

- Ultralytics YOLO, and models trained with it, are AGPL-3.0. Accepted, because the app is for personal use; an app that ships the model is published under the same licence.
- This settles the language before the recorded test, which the decision log had planned the other way round. If the recordings show the method does not work, revisit this decision.
- It flags too often: 22 of 32, against a target of about 1 in 8. Using the previous picture should help; not tested.
- Not suited to finished cards with many torn, touching holes.
- Not tried: a camera feed, a clean card, and the range laptops themselves.
- The app ships for Windows and Linux. The prototype was built for both and gave the same 26 of 32 on each.
- **Old processors need Microsoft's own ONNX Runtime library.** The build that the Rust `ort` library downloads by default needs AVX2 and crashed on every older processor emulated (Pentium T4400 type, Core 2, 2011 Core i). With Microsoft's 1.32.0 library loaded from a file next to the app, a test photo was read correctly on all three. Emulation shows that it runs, not how fast, and the window was not tested on old graphics.

## Where the prototype is

Code, model, training scripts and how to run it: branch [`prototype/yolo-egui`](https://github.com/AdelinaLuna/precision-scorer/tree/prototype/yolo-egui/prototype/yolo-egui), kept on purpose and not merged. It is throwaway code: a reference, not the start of the app.
