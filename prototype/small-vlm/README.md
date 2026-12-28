# PROTOTYPE: can LFM2-VL or SmolVLM read a shot from a photo?

Throwaway. Written from the model cards and the raw photos, without reusing the earlier VLM prototype's code, prompts or hole marks.

```bash
pip install -r requirements.txt
python probe.py LLAMA_SERVER MODEL.gguf MMPROJ.gguf              # 18 one-shot photos
python probe.py LLAMA_SERVER MODEL.gguf MMPROJ.gguf --tv DIR     # 4 TV photos (not in this repository)
python probe.py LLAMA_SERVER MODEL.gguf MMPROJ.gguf --tv-capture # 14 one-shot TV pictures
python rings.py                                                  # score and flag by geometry, no model
python jitter.py                                                 # how exact the hole position must be
python probe.py LLAMA_SERVER MODEL.gguf MMPROJ.gguf --cpu        # time four answers without a GPU
```

`LLAMA_SERVER` is the llama.cpp server binary; the script starts and stops it. Images stay on this machine. Raw answers go to `out/`.

## Answer, 2026-12-28

**They can tell whether a 40 mm patch contains a hole. They cannot say where it is or what it scores.** LFM2-VL-3B is the only one that also does this reliably on the TV picture.

One-shot photos (18: 10 centre shots, 8 others). "Patch" is a 40 mm square, 36 with a hole and 36 without.

| | LFM2-VL-3B | LFM2-VL-1.6B | LFM2.5-VL-1.6B | SmolVLM2-2.2B |
|---|---|---|---|---|
| Says "hole" on a patch with one | 32/36 | 34/36 | 36/36 | 33/36 |
| Says "hole" on a clean patch | 0/36 | 1/36 | 0/36 | 0/36 |
| Box within one pellet, patch (guessing gives about 3) | 11/36 | 6/36 | 10/36 | 0/36 |
| Box within one pellet, whole photo | 0/18 | 2/18 | 2/18 | 0/18 |
| Right score, whole photo | 1/18 | 4/18 | 4/18 | 3/18 |

Always answering "10" would score 10/18, so no model reads scores.

TV photos, 48 patches with a hole and 48 without. "Yes" on hole / "yes" on clean, for each wording:

| Wording | LFM2-VL-3B | LFM2-VL-1.6B | LFM2.5-VL-1.6B | SmolVLM2-2.2B |
|---|---|---|---|---|
| Same as on paper | 30 / 0 | 19 / 5 | 24 / 2 | 12 / 0 |
| TV 1 | 44 / 0 | 48 / 48 | 32 / 0 | 2 / 0 |
| TV 2 | 48 / 5 | 48 / 8 | 46 / 3 | 10 / 0 |
| TV 3 | 48 / 1 | 30 / 1 | 32 / 1 | 1 / 0 |

### One-shot TV pictures

The 14 pictures in `testdata/one-shot/tv-capture/`, target cropped out for the model. 28 patches with a hole, 30 without. Wordings as above, "yes" on hole / "yes" on clean.

| | LFM2-VL-3B | LFM2-VL-1.6B | LFM2.5-VL-1.6B | SmolVLM2-2.2B |
|---|---|---|---|---|
| Hole in patch? Paper wording | 17 / 0 | 11 / 3 | 23 / 0 | 8 / 0 |
| Hole in patch? TV 1 | 24 / 0 | 28 / 30 | 18 / 0 | 1 / 0 |
| Hole in patch? TV 2 | 28 / 5 | 27 / 8 | 26 / 2 | 6 / 0 |
| Hole in patch? TV 3 | 27 / 0 | 19 / 0 | 23 / 0 | 2 / 0 |
| Box within one pellet, patch | 6/28 | 2/28 | 4/28 | 0/28 |
| Box within one pellet, target | 3/14 | 0/14 | 3/14 | 0/14 |
| Right score | 6/14 | 0/14 | 1/14 | 0/14 |
| "Near a line?" yes on flagged / clean | 1/7, 0/7 | 7/7, 7/7 | 7/7, 7/7 | 7/7, 7/7 |

Always answering "10" would score 10/14. No model can tell which shots need review.

### Geometry instead of a model

`rings.py` fits the printed rings and measures from the pellet's edge to the nearest line. It is given the hole position, so it does not find the hole. It flags within 1 mm of a line, the definition of "borderline" in the test data.

| | Paper (18) | TV (14) |
|---|---|---|
| Right value | 18 | 13; the other is 0.1 mm off the 10 line and flagged |
| Agrees with the expected flag | 12 | 11 |
| Expected flags missed | 4, all clear X (1.4 mm or more inside) | 1, also a clear X (2.2 mm inside) |

With the hole position made wrong on purpose (160 tries each), unflagged wrong scores were 0 at 0.5 mm, 2 at 1 mm and 11 at 2.5 mm. So whatever finds the hole must be within about 0.5 to 1 mm. The models' boxes, when they hit at all on paper, were typically 2.4 to 3.9 mm off.

### Speed

CPU only (Core Ultra 9 386H): roughly 7 to 12 s per yes/no answer for LFM2-VL-3B and SmolVLM2, 4 to 11 s for LFM2.5-VL-1.6B. With an RTX 5090 Laptop, 0.1 to 0.2 s.

## Limits

- The TV result rests on 3 cards and 8 marked holes; the patches repeat them at different offsets. All are finished cards, not one shot at a time.
- The first TV wording was written after seeing the paper wording fail. The other two were not tuned, and the patches were drawn again.
- The one-shot TV pictures are edits of the same 3 cards, and the hole positions used by `rings.py` were marked by hand.
- No patch holds a tricky non-hole: a bolt, a sticker, a pen mark, an old patched hole.
- 12 of the 18 one-shot photos are AI-edited; 8 of those are one photo with the hole moved.
- The original SmolVLM-Instruct was not tested: its published GGUF rejects images ("Invalid token") in llama.cpp b13751 and b13759. SmolVLM2-2.2B is its successor.
- LFM models are under the LFM 1.0 licence: commercial use only below USD 10 million annual revenue. SmolVLM2 is Apache 2.0.

## Expected scores checked

Before the run, the 18 expected scores in `testdata/one-shot/` were checked against the printed rings. For the eight `gemini-*` photos the rings were fitted as ellipses and a 4.5 mm circle placed on the hole; the ten 10s were checked on enlarged crops. All 18 hold. `gemini-2` is ambiguous: its ragged hole touches the 4 line, but a 4.5 mm pellet at its middle misses it by 0.5 mm, so this test accepts 3 or 4.
