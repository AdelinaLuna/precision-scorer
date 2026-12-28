# Small VLMs for finding, counting and localizing very small objects or changes (evidence as of late 2026)

Quality tags used below:
- [P] = primary paper or official model card, page fetched.
- [S] = seen only in a search-result summary. Verify before quoting.
- [C] = community or single-author write-up, anecdotal.

Many arXiv IDs cited here are very recent preprints and not peer reviewed. Page fetches went through a summarizing model and several long pages were truncated.

## Benchmarks: pointing, grounding, counting, two-image change detection; which small model does best

### Takeaway
No benchmark found measures hole-sized or dot-sized targets across all the candidate models. On general pointing/counting, Qwen (3-VL / 3.5 at 4B) and Molmo2-4B lead the small class, while small VLMs are weak at dense tiny targets, at tight localization and at spotting low-level differences between two images.

### Cited Findings
Pointing (general, not tiny-specific)
- [P] Point accuracy at 384x384 input, pooled over 5,354 test images (Point-Bench, ScreenSpot-v2, Where2Place, RoboRefIt, RefCOCO), models retrained by the authors on common data. "Writes" = model writes coordinates: Qwen3-VL-4B 78.4; Qwen3.5-4B 76.0; Gemma-4-E4B 73.9; LFM2.5-VL-3B 73.8; Rex-Omni-3B 73.5; Qwen3-VL-2B 72.8; InternVL3.5-4B 72.7; LFM3-VL-2B 70.8; Qwen3.5-2B 69.4; InternVL3.5-2B 69.0; Qwen3.5-0.8B 62.8; InternVL3.5-1B 58.5. Their alternative "decision model" readout adds 1.9-4.4 points. SmolVLM2, Moondream, Florence-2, Molmo are not in the table. — [Small VLMs are fast self-checking pointing decision models](https://arxiv.org/html/2611.38866v1)
- [S] Same paper: Molmo2-4B averages 67.7 on Point-Bench vs 57.4 for the authors' 4B model, largely because a one-point readout caps counting at 19.4. — [arXiv 2611.38866](https://arxiv.org/pdf/2611.38866)
- [P] PointArena Point-Bench, out of the box (Overall / Counting): Qwen3.5-2B 25.25 / 10.20; Qwen3.5-4B 56.11 / 47.45; Qwen2.5-VL-7B 56.25 / 52.55; Molmo-72B 63.83 / 54.59. — [PointRL](https://arxiv.org/html/2608.25299)
- [S] A different report gives Molmo2-4B 68.5 and Qwen3.5-4B 64.4 on Point-Bench (column headers not confirmed). Conflicts with the 56.11 above, so protocols differ. — [ZAYA1-VL-8B report](https://arxiv.org/pdf/2605.08560)

Dense and tiny-object pointing
- [P] F1@Point on Dense200 / VisDrone: Qwen3-VL-4B 21.72 / 23.50; Molmo-7B 33.10 / 29.20 (externally reported row); Qwen3.5-9B 65.35 / 44.73; Rex-Omni (3B) 76.66 / 51.97; LocateAnything 78.07 / 57.30; GroundingPI-4B (authors' model) 81.27 / 67.47. Moondream not listed. — [GroundingPI](https://arxiv.org/html/2609.39601)

Counting
- [S] CountBench from Qwen's own cards: Qwen3.5-4B 96.3, Qwen3.5-2B 91.4, Qwen3-VL-4B 89.4; RefSpatialBench: 4B 54.6, Qwen3-VL-4B 45.3, 2B 32.9, 0.8B 23.5. — [Qwen3.5-4B card](https://huggingface.co/Qwen/Qwen3.5-4B), [Qwen3.5-0.8B card](https://huggingface.co/Qwen/Qwen3.5-0.8B/blob/main/README.md); a third-party page gives Qwen3.5-2B CountBench 80.5, contradicting the card — [whatmodel](https://github.com/jakemanger/whatmodel/blob/main/pages/model/qwen3-5-2b.md)
- [P] Vendor table, preliminary: CountBench (point) Moondream 3.1 90.35, Qwen3.5-9B 94.66, Gemma-4-12B 93.8. Moondream 3.1 is 9B (2B active), about 10 GB VRAM, and uses the "Moondream License", not Apache 2.0. — [Moondream 3.1 card](https://moondream.ai/models/moondream_3-1_9B_A2B)
- [P] Moondream 3.1 card limits: objects under about 12 px on the long edge are often missed (crop first); counts above about 50 are unreliable; adjacent identical objects get merged; multi-image reasoning is experimental. — [Moondream 3.1 card](https://moondream.ai/models/moondream_3-1_9B_A2B)
- [S] VLMs count reliably with one shape type but fail substantially when several shape types are mixed. — [VLMCountBench / "Can't even count to 20"](https://openreview.net/forum?id=5JN68XdDli)

Industrial defect localization
- [P] MMAD-BBox, 1-shot with normal template (mIoU % / ACC@IoU0.5 %): Qwen2.5-VL-7B 10.47 / 5.15; Qwen3-VL-8B 9.30 / 5.74; InternVL3.5-8B 16.34 / 12.54; Seed1.5-VL 16.58 / 12.50; fine-tuned Qwen2.5-VL-7B 23.30 / 17.35; AD-Copilot-Thinking 25.30 / 21.00. No results by defect size. All these are bigger than the edge candidates. — [AD-Copilot](https://arxiv.org/html/2603.13779v1)

Two-image change detection
- [P] DiffSpot (web UI screenshots, one CSS change): best of 13 frontier VLMs (Gemini 3.1 Pro) found only 40.7% of true changes; hard-tier recall under 23% for all; some open-weight models reported changes on 18-24% of unchanged pairs. — [DiffSpot](https://arxiv.org/html/2605.29615v1)
- [P] VDiff-Bench (two images, 4-way multiple choice): overall Gemini 3.1 Pro 89.6, Qwen3-VL-8B Thinking 59.5, InternVL3.5-8B 56.3, LLaVA-OV-7B 43.7; a text-only baseline scores 57.6. Open 7-8B models: 52.5-70.6% on semantic changes but only 8.7-33.3% on low-level changes, mostly answering "no difference". Some table columns in the paper look misaligned. — [VDiff-Bench](https://arxiv.org/html/2609.06245)
- [P] AD-Copilot: ordinary MLLMs encode each image separately and compare only at language level, so adding a normal template gives them little benefit; a cross-attention comparison encoder helps. — [AD-Copilot](https://arxiv.org/html/2603.13779v1)

### Inferences
- Among the user's candidates, Qwen3.5-4B / Qwen3-VL-4B has the best-supported case for pointing; Gemma 4 E4B and LFM are close on general pointing.
- Sub-2B models (SmolVLM2 256M/500M, Florence-2, Qwen3.5-0.8B) have either much weaker numbers or no pointing/counting evidence at this task.
- Qwen3.5-2B without pointing-specific training is weak on Point-Bench (25.25, counting 10.2), so "2B Qwen" is not safe out of the box; the 384px retrained figure (69.4) shows training recovers it.
- Counting many near-identical small marks in one call is the hardest case in every source; CountBench scores (2-10 objects) do not transfer.
- A before/after pair fed directly to a small VLM is unlikely to reveal a tiny new mark. Do the differencing outside the VLM (registration + image subtraction) and show the VLM crops.

### Gaps
- No pointing, counting or change-detection numbers on tiny targets for SmolVLM2, Florence-2, LFM2-VL (the user's 450M/1.6B), Gemma 4 E2B, or Moondream 2.
- No Molmo2-4B CountBenchQA or still-image counting figure retrieved ([Molmo2 report](https://arxiv.org/abs/2601.10611) not read). Molmo2 is reported [S] to be strong at video counting/pointing.
- The SoVG small-object grounding benchmark (CVPR 2026) could not be fetched (HTTP 403), so no per-model numbers. [S] It targets COCO instances under 100x100 px. — [poster page](https://cvpr2023.thecvf.com/virtual/2026/poster/36687)

## Attempts to use a VLM for bullet holes or target scoring

### Takeaway
Two searches found no VLM work on bullet holes or target scoring. Published automatic scorers use classical image processing or object detectors.

### Cited Findings
- [S] YOLOv8 and Detectron2 detect holes on shooting cards and classify score. — [MDPI AI 5(1):5](https://www.mdpi.com/2673-2688/5/1/5)
- [S] STC-YOLO plus BoT-SORT tracking on video, reported 92.8% scoring accuracy. — [SPIE](https://www.spiedigitallibrary.org/proceedings/Download?urlId=10.1117%2F12.3060446)
- [S] Chest-ring target system, real time, reported 96.9% mAP50 for hole detection; scores by distance from centre. — [IEEE](https://ieeexplore.ieee.org/ielx8/6287639/10820123/11105426.pdf?arnumber=11105426)
- [C] Open-source classical tool: contours below a set radius counted as holes. — [Target-Analysis](https://github.com/sigmondkukla/Target-Analysis/blob/main/README.md)

### Inferences
- A VLM as primary hole finder would be untested territory; detector or classical CV is the established route.
- Reported metrics above come from the authors' own data and are not comparable with each other.

### Gaps
- Absence of evidence only: forums, app stores and commercial products were not searched thoroughly.

## Techniques: tiling/cropping, upscaling, visual prompting, fine-tuning on synthetic data

### Takeaway
Cropping/tiling is the best-supported fix, provided tiles never shrink the target below the whole-image scale and overlap by at least one object. Upscaling is mixed, marker style matters a lot, and fine-tuning closes much of the gap but a small detector usually remains competitive and far cheaper.

### Cited Findings
Tiling and resolution
- [P] About 187,000 requests to 11-12 VLMs (frontier APIs plus Gemma 4 and Qwen3-VL): misses come from too few visual tokens per object and too much to report per call. Splits that never zoom out raised average recall where tokens-per-side S < 1.5; splits that zoom out lowered recall in 19 of 21 settings; their tile rule raised recall significantly in 5 of 10 settings, by up to +0.28 (0.62 to 0.90). — [Why VLMs miss small objects](https://arxiv.org/html/2610.09313v1)
- [P] Same paper: a fixed 44 px tile recipe lowered recall in 19 of 21 cells; enlarging crops without new pixels helped GPT-5.6 (+0.11) but not significantly Claude Sonnet 5.5; a high-resolution mode dropped GPT-5.6 from 0.89 to 0.33 F1 on full sheets. — [same](https://arxiv.org/html/2610.09313v1)
- [P] A self-check that says "no" on 36.9% of images, followed by re-reading those at 1 MP, beats re-reading the same number at random. — [arXiv 2611.38866](https://arxiv.org/html/2611.38866v1)
- [P] Moondream recommends calling point() on a cropped region for tiny objects. — [Moondream 3.1 card](https://moondream.ai/models/moondream_3-1_9B_A2B)

Visual prompting
- [S] Changes in marker size, shape, colour and label position swing accuracy by up to 13% (Qwen2.5-VL on BLINK); a smaller marker cost 10+ points. — [Visually prompted benchmarks are surprisingly fragile](https://arxiv.org/html/2512.17875v1)
- [S] Set-of-Mark helps GPT-4V grounding; another study reports it generally hurts LLaVA-based models. — [SoM](https://arxiv.org/html/2310.11441v1)

Fine-tuning and synthetic data
- [P] PointRL (RL with verifiable point rewards): Qwen3.5-2B Point-Bench 25.25 to 56.82 (counting 10.20 to 55.10); 4B 56.11 to 65.58. — [PointRL](https://arxiv.org/html/2608.25299)
- [P] Fine-tuning Qwen2.5-VL-7B on defects more than doubled mIoU (10.47 to 23.30), still low in absolute terms. — [AD-Copilot](https://arxiv.org/html/2603.13779v1)
- [C] PCB defects, one repo: 50 labelled images Florence-2 and YOLO11n tie at F1 0.81; 857 images 0.95 vs 0.94; Florence-2 112 ms and 926 MB vs 7 ms and 10 MB; Florence-2 often assigned the wrong class. — [vlm_defect_inspection](https://github.com/Prashant-Bhar8waj/vlm_defect_inspection)
- [S] Roboflow: fine-tuned Florence-2 worse than YOLOv8 for detection. — [Roboflow guide](https://blog.roboflow.com/fine-tune-florence-2-object-detection/)
- [S] Industrial spills (not tiny objects): LoRA on Qwen2.5-VL with 2,000 synthetic images; with synthetic data, VLMs and detectors became comparable. — [SynSpill, ICCVW 2025](https://openaccess.thecvf.com/content/ICCV2025W/VISION'25/papers/Baranwal_SynSpill_Improved_Industrial_Spill_Detection_With_Synthetic_Data_ICCVW_2025_paper.pdf)

### Inferences
- For a prototype: rectify and tile at native resolution, never downscale the full frame to 384-1000 px and expect tiny marks to survive.
- Synthetic holes pasted on real target backgrounds are a plausible training source for a detector or a VLM, but no source tests this for tiny marks with synthetic-only training.

### Gaps
- No study isolates upscaling versus native crops for models at 4B or below on tiny objects.
- No synthetic-only fine-tuning result for tiny-object detection with a small VLM.

## Where a VLM does help in such a pipeline (auto-labelling, checking a candidate crop, reading handwritten numbers)

### Takeaway
The plausible roles are verifier of detector crops and reader of text, not primary detector. Verification cuts false positives but also drops some true positives; digit-reading evidence for small models is essentially missing.

### Cited Findings
- [S] Gemma 3 verifier on YOLOv11s detections (UAV vehicles) cut false positives but sometimes rejected true positives. — [degree thesis](https://www.diva-portal.org/smash/get/diva2:2001940/FULLTEXT01.pdf) (student work)
- [S] On a labelled verification test, a VLM verifier had false-positive rate 0.033 vs 0.187 for CLIP similarity (synthetic data filtering). — [TMI](https://arxiv.org/pdf/2607.08201)
- [S] VLM verification review flags held only about 25% of false positives in a driving annotation pipeline. — [HESTIA](https://arxiv.org/pdf/2611.35146)
- [S] A detector-gated VLM only sees what the detector proposes, so detector misses are not recovered. — [Roboflow](https://roboflow.com/blog/vlm-hallucination-in-video-analytics)
- [S] Qwen2.5-VL-7B on a handwritten table dataset: 93-99% base, 94-99.5% fine-tuned; 1 vs 7 confusion and cell borders are error modes. Secondary summary, 7B not a sub-4B model. — [AI Singapore](https://learn.aisingapore.org/2025/05/fine-tuning-vllms-for-document-understanding/)
- [P] OCR from small VLMs can produce plausible but wrong text with no warning (stated for Moondream 3.1; text under about 10 px often misread). — [Moondream 3.1 card](https://moondream.ai/models/moondream_3-1_9B_A2B)

### Inferences
- Suggested split: classical CV or a small detector proposes; VLM (Qwen 4B class first) judges each upscaled crop, ideally a before/after crop pair, and reads handwritten numbers; a human reviews disagreements.
- Auto-labelling with a larger VLM should be spot-checked, given the weak MMAD-BBox IoU and dense-pointing scores; training labels for a detector from a small VLM's raw coordinates would be noisy.
- Measure verifier recall and false-positive rate on own crops, including no-change pairs, since published figures do not transfer.

### Gaps
- No study of VLM auto-labelling quality for tiny marks.
- No current benchmark of sub-4B VLMs on handwritten numbers.
- No study of a small VLM judging before/after crop pairs for new marks.
