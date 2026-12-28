# One-shot test photos

Test data. `camera/` holds pictures of real cards (WhatsApp copies and crops). `simulated/` holds AI-edited pictures: one real photo with the shot moved around (`gemini-*`), or an upscaled or extended copy of a camera picture. The Google provenance records in those files are kept. `tv-capture/` holds photos of the range's TV. The 33-2 and 33-7 pictures are edited: the original photos show finished cards, and each copy keeps one shot.

## How far to trust these pictures

Most of them are heavily edited, some in plain Paint, and the edits left marks. They are hard cases for a detector, but not clean synthetic samples, and they do not represent what the app will see at the range. A detector may react to an edit instead of a hole, or be blamed for one. Clean the leftovers before judging a detector on them; real shot-by-shot recordings are better still.

Leftovers seen so far:

- `tv-capture/*_33-7_cropped-10_flagged.jpg` and `*_33-7_cropped-9_flagged.jpg`: a dark dot in the bullseye that looks like a second hole. The first also has a reddish smudge between the hole and the ring.
- `tv-capture/*_33-2_score-10.jpg`: a smaller dark mark in the bullseye, and blocky patches where holes were painted over. The patches are also in `*_33-2_score-10_flagged.jpg`.
- `tv-capture/*_33-7_cropped-8.jpg`: the centre rings are smeared away.
- `tv-capture/*_rolling-band-*.jpg`: the inner ring is patched and looks square, except in the X picture.
- `simulated/gemini-*`: the ring spacing does not match the nominal card, by up to about 2 mm at the outer rings.

## Expected scores

Whole ring values, judged by eye from the picture, **not** from measuring the card. A hole touching a ring line gets the higher value. "Borderline" means within about 1 mm of changing.

"Flagged" follows the manual process at the range. The scorer looks at the TV: if the shot looks clean, the score is marked. If confidence is low, or the hole is near a line or otherwise ambiguous, the target ID (the "Card" column) is marked so that the card is checked in person later. An unnecessary flag is better than a missed one.

| Photo | Card | Expected | Note |
|---|---|---|---|
| `simulated/gemini-1.jpg` | 2-6 | 3 | borderline |
| `simulated/gemini-2.jpg` | 2-6 | 4 | borderline: touches the 4 line; high confidence but still "to be flagged for human-review" |
| `simulated/gemini-3.jpg` | 2-3 | 8 | borderline: could be 9; high confidence 8 but still "to be flagged for human-review" |
| `simulated/gemini-4.jpg` | 2-6 | 3 | |
| `simulated/gemini-5.jpg` | 2-4 | 6 | |
| `simulated/gemini-6.jpg` | 2-6 | 4 | borderline: touches the 4 line; high confidence but still "to be flagged for human-review" |
| `simulated/gemini-7.jpg` | 2-5 | 4 | |
| `simulated/gemini-8.jpg` | 2-6 | 4 | |
| `simulated/card-x_upscaled.jpg` | X | 10 | additionally marked "X" (bullseye) |
| `simulated/card-2-3_upscaled.jpg` | 2-3 | 10 | high confidence 10, but to be marked for review for potential additional "X" |
| `simulated/card-2-2_outpainted.jpg` | 2-2 | 10 | additionally marked "X" with high confidence but marked for later human review |
| `simulated/card-2-1_outpainted.jpg` | 2-1 | 10 | additionally marked "X" with high confidence but marked for later human review |
| `camera/card-2-1_crop.jpg` | 2-1 | 10 | additionally marked "X" with high confidence but marked for later human review |
| `camera/card-2-2_crop.jpg` | 2-2 | 10 | additionally marked "X" with high confidence but marked for later human review |
| `camera/card-2-3.jpg` | 2-3 | 10 | high confidence 10, but to be marked for review for potential additional "X" |
| `camera/card-22-3.jpg` | 22-3 | 10 | additionally marked "X" with high confidence |
| `camera/card-issf.jpg` | ISSF, no label | 10 | additionally marked "X" with high confidence |
| `camera/card-x_closeup.jpg` | X | 10 | additionally marked "X" with high confidence |
| `tv-capture/20230708_180554_74-6_score-10_flagged-for-X.jpg` | 74-6 | 10 | flagged: potential additional "X"; `20230708_180554_74-6.heic` is the same picture |
| `tv-capture/20251215_212248_33-2_score-10.jpg` | 33-2 | 10 | |
| `tv-capture/20251215_212248_33-2_score-10_flagged.jpg` | 33-2 | 10 | flagged: potential additional "X" |
| `tv-capture/20251215_212248_33-2_score-X.jpg` | 33-2 | 10 | additionally marked "X" |
| `tv-capture/20251215_212248_33-2_score-X_flagged-2.jpg` | 33-2 | 10 | additionally marked "X"; flagged |
| `tv-capture/20251215_213935_33-7_cropped-X.jpg` | 33-7 | 10 | additionally marked "X" |
| `tv-capture/20251215_213935_33-7_cropped-10_flagged.jpg` | 33-7 | 10 | flagged: borderline, could be 9 |
| `tv-capture/20251215_213935_33-7_cropped-9_flagged.jpg` | 33-7 | 9 | flagged: borderline, could be 10 |
| `tv-capture/20251215_213935_33-7_cropped-8.jpg` | 33-7 | 8 | |
| `tv-capture/20251215_214008_33-7_rolling-band-X.jpg` | 33-7 | 10 | additionally marked "X" |
| `tv-capture/20251215_214008_33-7_rolling-band-10_flagged.jpg` | 33-7 | 10 | flagged: borderline, could be 9 |
| `tv-capture/20251215_214008_33-7_rolling-band-9.jpg` | 33-7 | 9 | |
| `tv-capture/20251215_214008_33-7_rolling-band-9_flagged.jpg` | 33-7 | 9 | flagged: borderline, could be 10 |
| `tv-capture/20251215_214008_33-7_rolling-band-8.jpg` | 33-7 | 8 | |

Not single-hole, so not in the table: `camera/cards-2-1_2-2_2-3_composite.jpg` (three cards) and `camera/cards-22-3_issf.jpg` (two cards). Every hole in them is a 10.

`truth.json` holds hole centres marked by eye for `camera/` and `simulated/`, in pixels of the photo scaled to 1200 px on its long side.
