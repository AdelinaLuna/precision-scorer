# Decision log

What was decided and why, for later arguing. Scope is tracked in [issue #1](https://github.com/AdelinaLuna/precision-scorer/issues/1), test material in [issue #2](https://github.com/AdelinaLuna/precision-scorer/issues/2). Terms are in [GLOSSARY.md](../GLOSSARY.md). All entries are from 2026-12-28 unless they say otherwise.

## Product

| Decision | Why |
|---|---|
| The trial runs beside manual scoring, with no other software integration | To see whether it is a useful add-on for keeping score |
| v1 covers competition mode only: clean target, one shot at a time | Old and overlapping holes are the hardest cases; a clean target also allows calibration |
| Scores are per shot, not per hole | Two shots can share a hole |
| A series is one card; the operator ends it, no fixed shot count | Shot counts at the range are not yet known |
| Scores are preliminary; the card is official | The picture cannot support an official score |
| Operator may add, move or delete shots, with a mandatory comment | Corrections must be explainable later |
| Whole ring values, no decimals (working assumption) | Decimals read from a TV picture would suggest false precision |
| Every assigned score has a confidence score | The operator needs to see which scores to check |
| The operator sees a "check this" flag and its reason; the confidence number is only saved | A percentage means little until measured against manual scoring |
| The whole app is in Brazilian Portuguese (default) and English, including every flag reason | The operators at the range read it; cheaper to do from the start |
| New shots are recorded without waiting for confirmation | Confirming each one adds work beside manual scoring |
| Each series is saved: pictures, scores, corrections, comments, manual total | Needed to measure the trial; becomes test material |
| Asking the operator about 1 shot in 8 is acceptable (starting target) | To be agreed with the range |
| A photo in v1 only checks a finished series against the app total | Merged holes make scoring from one photo a later step |
| Trial succeeds if, over 10+ series, 95% of per-shot values match manual scoring before correction | A measurable bar |

## Engineering

| Decision | Why |
|---|---|
| Webcam on the TV first | [ADR 0001](adr/0001-webcam-on-tv-first.md) |
| Test on 50+ manually scored shots before any accuracy claim or use at the range | Cheapest way to prove the approach wrong. Until 2026-12-29 this was also required before building; the YOLO prototype was judged enough to start ([spec](https://github.com/AdelinaLuna/precision-scorer/issues/3)) |
| v1 starts fresh on the `dev` branch; only documentation is borrowed from the experiments | The one experiment that ran is not therefore the best design |
| ~~Choose language and stack only after the throwaway test on recorded shots~~ | Replaced on 2026-12-29 by ADR 0002. The recorded test still decides whether the method is good enough |
| A small YOLO model finds the hole, plain geometry scores it, in a Rust/egui app (2026-12-29) | [ADR 0002](adr/0002-yolo-finds-the-hole-in-a-rust-egui-app.md) |
| The app ships for Windows and Linux (2026-12-29) | Asked for by the maintainer. A native Windows build also avoids WSL's display, which crashed once during testing |
| The app suggests the target ID it reads on the clean card; the operator confirms it (2026-12-29) | Saves typing. A misread ID would send the operator to the wrong card, so it is never accepted silently ([test](#target-id-reading-test-2026-12-29)) |
| Series can be exported to a CSV file, one row per shot (2026-12-29) | For keeping and sharing scores outside the app |
| The screen is separate from the scoring (2026-12-29) | The look and flow of the app are not designed yet and must be cheap to change. The core knows nothing about the screen: the screen shows the state it is given and sends operator actions back. Colours, sizes and texts each live in one place |
| The app does not read HEVC video; it says so and shows how to convert (2026-12-29) | Decoding it would need extra software. The maintainer converts such files |
| AGPL-3.0 is acceptable (2026-12-29) | The app is for personal use; Ultralytics YOLO and models trained with it need it |
| Bring `main` into other branches by merge, not rebase | Keeps history traceable |
| `AGENTS.md` is the main agent file; `CLAUDE.md` and `GEMINI.md` point to it | One source for all agents |

## Open

- **Webcam capture from Rust, and speed and graphics on the range laptops.** Neither has been tried ([ADR 0002](adr/0002-yolo-finds-the-hole-in-a-rust-egui-app.md)).
- Below what confidence value the operator is asked.
- Model, processor, RAM and operating system of the range laptop.
- Line-touching shots, inner tens and shared holes as judged at the range ([questionnaire](questionnaires/range-setup-en.md)).
- Whether the video signal can be tapped, and whether a camera can point at the card.
- Whether about 1 flag in 8 shots is still the right target, now that a needless flag is preferred to a missed one.

## VLM test, 2026-12-28

Question: can a small vision-language model point at pellet holes without training? The prototype was scrapped on 2026-12-28; its code and method are in commit `ed4d78d` (`prototype/vlm/`). Eight example photos, CPU only, a new laptop. True holes were marked by eye; merged clusters were not scored.

| | Qwen3.5-4B | Qwen3.5-2B |
|---|---|---|
| Holes found, paper (of 22) | 22 | 11 |
| False holes, paper | 5, all on one card | 8 |
| Holes found, TV (of 3) | 3 | 1 |
| False holes, TV | 16 | 6 |
| Median centre error | 0.5 mm | 0.8 mm |
| Seconds per image tile (4 per photo) | 38 | 24 |

Reading: 4B is too slow to be the main shot finder and invents holes on the TV picture; 2B is not usable as tried. Still untested: 4B checking one crop that frame differencing proposes, which needs shot-by-shot recordings. Nothing is decided.

## One-shot photo test, 2026-12-28

Question: how do the three detectors do on one-shot cards? 20 photos: 8 camera pictures (WhatsApp copies or crops) and 12 simulated or AI-edited ones. Photos and expected scores: `prototype/testdata/one-shot/` on `dev`. Expected values and hole centres were judged by eye.

| | Frame differencing | Qwen3.5-4B | `claude-opus-45` app, auto |
|---|---|---|---|
| Photos run | 8 (Gemini shots) | 14 (stopped early) | 20 |
| Holes found | 8 of 8 | 13 of 14 | 7 of 23 |
| False holes | none | 18 | 102 |
| Values right | 5 of 8 | not measured | 5 of the 7 found |
| Time per photo | not measured | about 100 s | not measured |

- **Frame differencing:** the 3 wrong values were all near a ring line and flagged. But all 8 shots were flagged; the target is about 1 in 8. Its "clean card" was the median of the same 8 shots, not a real photo, so this favours it.
- **Calibration:** clicking the outermost pixels of the black circle put the centre about 1 mm off on a tilted card. Click where the number axes cross the edge of the circle. The app must say so, or fit the printed rings.
- **`claude-opus-45`:** searches only inside the black circle, so it cannot see outer holes. It also missed clear holes inside it (cause not checked). With a calibration computed for 9 photos in place of the manual clicks it found 1 of 9 holes, with 37 false ones.
- **Limits:** all real holes are near the centre. The simulated shots are one base photo with the hole moved. No real before/after pair exists.

## LFM2-VL and SmolVLM test, 2026-12-28

Question: can either read a shot from a photo? A fresh prototype, independent of the earlier VLM test. The prototype was scrapped on 2026-12-28; its code and full results are in commit `2799cea` (`prototype/small-vlm/`). Four models: LFM2-VL-3B, LFM2-VL-1.6B, LFM2.5-VL-1.6B, SmolVLM2-2.2B.

| | Paper, 18 photos | TV, 14 pictures |
|---|---|---|
| Right score, best model | 4 of 18 | 6 of 14 |
| Right score, always answering "10" | 10 of 18 | 9 of 14 |
| "Is there a hole in this 40 mm patch?", LFM2-VL-3B | 32 of 36, no false alarms | 24 to 28 of 28, 0 to 5 false alarms in 30 |
| Right score from ring geometry, hole position given | 18 of 18 | 13 of 14, the other flagged |

Lessons:

- **Do not ask a small VLM for a score, a position or whether to review.** All were unreliable. Asked if a hole is near a line, three of the four said yes to every picture.
- **They can say whether a patch holds a hole.** Only LFM2-VL-3B does so reliably on the TV, at 7 to 12 s per answer on a new laptop's CPU. Its possible use is to double-check a spot that another method proposes.
- **Wording matters as much as the model.** Naming the TV in the question raised LFM2-VL-3B from 17 to between 24 and 28 of 28, and one such wording made LFM2-VL-1.6B say yes to everything. Test several wordings, always with clean patches too.
- **Plain geometry does the scoring.** Fitting the printed rings means tilt needs no clicks, and a hole within 1 mm of a line can be flagged. The script was scrapped too; it is in commit `afe42b3` (`prototype/rings/`).
- **Finding the hole is the open problem.** The position must be right to within about 0.5 to 1 mm. Boxes from the models were typically 2.4 to 3.9 mm off when they hit at all.
- **Fit every ring.** Working outwards from one ring was up to 2 mm wrong on the AI-edited photos.
- **The test pictures limit all of this.** Most are heavily edited, some in plain Paint, with visible leftovers. The TV pictures show only three cards. They are hard cases, not a sample of real input. Clean them up, or better, record real series shot by shot.

Nothing is decided about using a model.

From the range, same day: the handwritten number on a card is its target ID. Today a scorer looks at the TV, marks a clean shot's score, and otherwise notes the target ID to check that card in person. A needless flag is better than a missed one.

## YOLO and Rust/egui test, 2026-12-29

Question: is YOLO viable for finding the hole, and can a Rust/egui app run it? **Yes to both, for one shot at a time.** Code, model and full results: branch [`prototype/yolo-egui`](https://github.com/AdelinaLuna/precision-scorer/tree/prototype/yolo-egui/prototype/yolo-egui).

A 2.4M-parameter YOLO26n, trained only on 6,000 drawn cards, tested on the 32 one-shot photos:

| | Paper, 18 | TV, 14 |
|---|---|---|
| Surest detection is the real hole | 18 | 14 |
| Median position error | 0.21 mm | 0.58 mm |
| Right score | 15 | 11 |
| Wrong score without a flag | 0 | 0 |

- **No clicks.** The model also finds the 9 ring, which gives centre and scale; the printed rings are then fitted. The box around the whole black disc was 2 to 5 mm off as a centre, so do not use that.
- **Drawn cards are enough to start.** No labelled photos were needed.
- **Too many flags:** 22 of 32, mostly for a possible second hole. Comparing with the previous picture should remove most of them.
- **Not for finished cards** with many torn, touching holes: several are missed.
- **Speed:** 0.08 to 0.4 s per photo on a new laptop's processor, depending on what else was running. The range laptop is not measured. If it is too slow, read less often, or use a 640 px model on the part of the picture around the target: accurate in the test, and about half the time once the target's place is known. That second way has not been tried on a feed.
- **Marks on the board or card look like holes.** On a made-up video of edited TV photos, a pale mark at the lower edge was read as a 3 in every frame, and in 4 of 9 as the surest hole. The clean-card step below is therefore needed, not optional.
- **Linux builds** only start on systems as new as the one they were built on, so build on the oldest version the app must run on.
- **Limits:** few cards, mostly edited photos, and the set-up was chosen on these same photos. Real shot-by-shot recordings, starting from a clean card, are the next test.

## Camera feed plan, 2026-12-29

Not built or tested. It follows from the YOLO test and competition mode: start on a clean card, one shot at a time.

1. **Clean card.** Read it for a second or two. Remember every mark that already looks like a hole (board damage, the bullseye) and what it looks like. Ignore it only while the picture there stays the same; otherwise a shot in the bullseye would be missed.
2. **Watch.** Read about 2 frames per second. One reading takes about 0.08 s on a new laptop.
3. **Shot detected.** A new hole counts once it is seen in the same place in several frames in a row. This rejects flicker, the rolling band and a passing hand.
4. **Score.** Combine the position over those frames, score it, add it to the known holes, wait for the next.

Compare positions in mm on the card, not in pixels, so that a small camera bump does not matter. If the rings are lost, pause.

Known to stay hard:

- **Touching holes.** YOLO may see two as one. If the picture changed there, flag it.
- **A shot through an existing hole.** Nothing to see; the operator adds it.
- **Shots near a line.** Still flagged. More frames reduce random error, not a steady offset.
- **The camera.** 1080p should be enough if the TV fills the picture, because the model works at 960 px. Focus, exposure and flicker are unknown. WSL had no camera, so a live version should run as a normal Windows program; recorded video works anywhere.

**Needed first:** a video of the TV from a fixed camera, starting on a clean card, with 5 to 10 shots and the manual score of each. It also gives the first test of false alarms on a clean card.

## Target ID reading test, 2026-12-29

Question: can the app read the number written on a card? **Mostly, with a small text reader; YOLO only finds where text is.** The ready-made RapidOCR 3.10.1 was tried from Python on 13 sample photos, each in four rotations, without training.

| Photos | Read right |
|---|---|
| CRT TV: 33-2, 33-7 | 5 of 5, one with a rolling band |
| Other TV picture: 74-6, written sideways | 0 of 1 |
| Cards and edited copies | 4 of 7; missed 2-1, 2-3 and 22-3 |

- Accepting only text of the form number-number, no wrong ID was read. Without that rule, printed ring numbers came through.
- A few seconds per look on a new laptop, so read it once per card, in the background.
- Few cards, probably one handwriting on the TV. Not tried from Rust.

## Flag reasons

| English | Português (BR) |
|---|---|
| Near a ring line | Perto da linha de um anel |
| Overlapping hole | Furos sobrepostos |
| Poor picture | Imagem ruim |
| Possible second hole | Possível segundo furo |
| Not sure this is a hole | Não é certo que seja um furo |
| Change at an existing hole | Mudança em um furo existente |

The last three were added on 2026-12-29. A native speaker has not checked them yet.
