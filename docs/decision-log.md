# Decision log

What was decided and why, for later arguing. Scope is tracked in [issue #1](https://github.com/AdelinaLuna/precision-scorer/issues/1), test material in [issue #2](https://github.com/AdelinaLuna/precision-scorer/issues/2). Terms are in [GLOSSARY.md](../GLOSSARY.md). All entries are from 2026-12-28.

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
| Test with a throwaway script on 50+ manually scored shots before building the app | Cheapest way to prove the approach wrong |
| v1 starts fresh on the `dev` branch; only documentation is borrowed from the experiments | The one experiment that ran is not therefore the best design |
| Choose language and stack only after the throwaway test, written in Python without committing the app to it | The test shows what the vision part needs |
| Bring `main` into other branches by merge, not rebase | Keeps history traceable |
| `AGENTS.md` is the main agent file; `CLAUDE.md` and `GEMINI.md` point to it | One source for all agents |

## Open

- **Language and stack.** The research suggests Python, OpenCV and PySide6 with no trained model at first. Decided after the throwaway test. See [candidate options](research/live-target-scoring/candidate-options.md).
- Below what confidence value the operator is asked.
- Model, processor, RAM and operating system of the range laptop.
- Line-touching shots, inner tens and shared holes as judged at the range ([questionnaire](questionnaires/range-setup-en.md)).
- Whether the video signal can be tapped, and whether a camera can point at the card.
- Meaning of the handwritten numbers on cards.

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

Question: can either read a shot from a photo? A fresh prototype, independent of the earlier VLM test: `prototype/small-vlm/` on branch `prototype/small-vlm`.

- **No** for position and score: scores were right on 1 to 4 of 18 photos, and boxes landed within one pellet on at most 11 of 36 patches.
- **Yes** for "is there a hole in this 40 mm patch?" on paper: 32 to 36 of 36 found, at most 1 false alarm in 36.
- **On the TV picture only LFM2-VL-3B holds up:** 44 to 48 of 48 found, 0 to 5 false alarms in 48, across three wordings that mention the TV (30 of 48 with the paper wording). This rests on 3 finished cards.
- About 7 to 12 s per answer on a CPU.

- **On the 14 one-shot TV pictures** the pattern is the same: LFM2-VL-3B says "hole" on 24 to 28 of 28 patches and on 0 to 5 of 30 clean ones. It scores 6 of 14 right, fewer than always answering "10", and no model can tell which shots need review.
- **Plain geometry does the scoring:** fitting the printed rings gives the right value on 31 of 32 photos, and flags the other. It must be given the hole position to within about 0.5 to 1 mm.

Nothing is decided. The possible use of a model is a yes/no check of a spot that another method proposes.

## Flag reasons

| English | Português (BR) |
|---|---|
| Near a ring line | Perto da linha de um anel |
| Overlapping hole | Furos sobrepostos |
| Poor picture | Imagem ruim |
