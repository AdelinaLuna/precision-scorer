# Candidate options

Recorded 2026-12-28 from a handover note supplied to the project, checked against the [research report](report.md) and [notes](notes/). **This page records the options, not the decision**, which is [ADR 0002](../../adr/0002-yolo-finds-the-hole-in-a-rust-egui-app.md). Claims marked "unverified" were not checked.

## Models and methods

| Candidate | For | Against | Standing |
|---|---|---|---|
| Frame differencing on a rectified picture | No training data; explainable | Weak on overlapping holes and camera bumps | First to test |
| Small CNN that checks the difference blob | Small; targets the observed failures | Needs logged and synthetic shots | If differencing falls short |
| YOLO11n-pose or YOLOv8n-pose (hole centre as keypoint) | 2.9M to 3.3M parameters; gives a centre point | **AGPL-3.0 or paid**, including trained weights; this repo is public and has no licence yet | AGPL accepted on 2026-12-29. A plain YOLO26n detector (2.4M, box centre as the hole centre) was tried and chosen |
| D-FINE N/S, RF-DETR Nano | Apache-2.0 | Box, not centre; RF-DETR Nano has 30.5M parameters | Candidate full detector |
| RF-DETR Atto/Femto/Pico | 7.4M to 8.4M parameters | PML 1.0 licence, not Apache | Unlikely |
| DEIMv2 Atto/Femto | About 0.5M to 1.0M parameters | Licence file needs reading; small boxes may need tuning (unverified) | Candidate after licence check |
| Small vision-language models (SmolVLM2, Qwen3-VL, Gemma, Moondream 2, Florence-2, LFM2-VL) | No training for a first try; could read handwritten card numbers | Coarse positions, slow on old CPUs, weak at counting | Not for scoring; possible for reading card numbers. Sizes and licences in the note are unverified |

Latency: the vendor lists about 10 ms CPU for both nano pose models on its own benchmark hardware. That says nothing about an old laptop; measure on the real one.

## Processing steps suggested

| Step | Assessment |
|---|---|
| Gaussian or bilateral blur against scan lines | Try it, but blur also erodes a small hole |
| Average 3 to 5 frames or a moving average against flicker | Take a median only after the picture settles, so a new shot is not smeared. Brazil is 60 Hz (PAL-M), if that is the site standard |
| Homography from the TV screen outline to a 640x640 grid | The screen outline is not the card, and a homography does not remove tube curvature, so rings will not be exact circles. Fit to the printed rings instead |
| Detect the black aiming mark to align | Good seed for the ring fit |
| Difference frames and de-duplicate coordinates | Agrees with the research |

## Sharing between Python and Rust

One target definition file (ring diameters and pellet size), one ONNX model through ONNX Runtime (`onnxruntime` in Python, `ort` in Rust) and one pure scoring function would let either language be used. The first and last are cheap and worth doing whatever is chosen. Maintaining both apps is not planned: v1 is one new app on `dev`.

## Synthetic training data

Worth keeping for when a model is needed:

1. Render clean cards from the ring diameters.
2. Paste real or generated holes (dark core, torn light halo) at known centres.
3. Degrade like a TV picture: scan lines, moire, barrel distortion, tilt (the note suggests 15 degrees; measure the real angle), glare, low contrast, frame blending.

Synthetic data can train. It cannot prove accuracy: that needs real, manually scored shots.

## Points in the note that conflict with decisions

- It asks for ISSF decimal scores. The project uses whole ring values.
- It asks to evaluate and continue both existing apps. v1 starts fresh, and the language is undecided.
