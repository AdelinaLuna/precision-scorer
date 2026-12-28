# One-shot test photos

Test data. `camera/` holds pictures of real cards (WhatsApp copies and crops). `simulated/` holds AI-edited pictures: one real photo with the shot moved around (`gemini-*`), or an upscaled or extended copy of a camera picture. The Google provenance records in those files are kept.

## Expected scores

Whole ring values, judged by eye from the picture, **not** from measuring the card. A hole touching a ring line gets the higher value. "Borderline" means within about 1 mm of changing.

| Photo | Card | Expected | Note |
|---|---|---|---|
| `simulated/gemini-1.jpg` | 2-6 | 3 | borderline |
| `simulated/gemini-2.jpg` | 2-6 | 4 | ambiguous: the ragged hole touches the 4 line, but a 4.5 mm pellet at its middle misses it by 0.5 mm (3) |
| `simulated/gemini-3.jpg` | 2-3 | 8 | borderline: could be 9 |
| `simulated/gemini-4.jpg` | 2-6 | 3 | |
| `simulated/gemini-5.jpg` | 2-4 | 6 | |
| `simulated/gemini-6.jpg` | 2-6 | 4 | borderline: touches the 4 line |
| `simulated/gemini-7.jpg` | 2-5 | 4 | |
| `simulated/gemini-8.jpg` | 2-6 | 4 | |
| `simulated/card-x_upscaled.jpg` | X | 10 | |
| `simulated/card-2-3_upscaled.jpg` | 2-3 | 10 | |
| `simulated/card-2-2_outpainted.jpg` | 2-2 | 10 | |
| `simulated/card-2-1_outpainted.jpg` | 2-1 | 10 | |
| `camera/card-2-1_crop.jpg` | 2-1 | 10 | |
| `camera/card-2-2_crop.jpg` | 2-2 | 10 | |
| `camera/card-2-3.jpg` | 2-3 | 10 | |
| `camera/card-22-3.jpg` | 22-3 | 10 | |
| `camera/card-issf.jpg` | ISSF, no label | 10 | |
| `camera/card-x_closeup.jpg` | X | 10 | may be the same card as 22-3 |

Not single-hole, so not in the table: `camera/cards-2-1_2-2_2-3_composite.jpg` (three cards) and `camera/cards-22-3_issf.jpg` (two cards). Every hole in them is a 10.

`truth.json` holds hole centres marked by eye, in pixels of the photo scaled to 1200 px on its long side.
