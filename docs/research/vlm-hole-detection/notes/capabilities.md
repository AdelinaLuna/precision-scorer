# VLM capabilities for small-hole location (checked 2026-12-28)

## 1. Names, sizes, licences

### Takeaway
Most of the user's list is right. Corrections: Moondream's newest (3.1) is not Apache, LFM has a USD 10M revenue cap and a newer 2.5 generation, and "Gemma Edge" is Gemma 4 E2B/E4B.

### Cited Findings
| Model | Params (safetensors total) | Licence | Source |
|---|---|---|---|
| SmolVLM2 256M / 500M / 2.2B | 0.26 / 0.51 / 2.25B | Apache 2.0 | [256M](https://huggingface.co/HuggingFaceTB/SmolVLM2-256M-Video-Instruct), [500M](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct), [2.2B](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct) |
| Qwen3.5 0.8B / 2B / 4B (natively multimodal) | 0.87 / 2.27 / 4.66B | Apache 2.0 | [0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B), [2B](https://huggingface.co/Qwen/Qwen3.5-2B), [4B](https://huggingface.co/Qwen/Qwen3.5-4B) |
| Qwen3-VL 2B (older) | 2.13B | Apache 2.0 | [card](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) |
| Gemma 4 E2B / E4B | 2.3B / 4.5B "effective" (5.1B / 8B with embeddings) | Apache 2.0 | [E2B card](https://huggingface.co/google/gemma-4-E2B-it) |
| Moondream 2 (2B) | 1.93B | Apache 2.0 | [card](https://huggingface.co/vikhyatk/moondream2) |
| Moondream 3.1 9B A2B | 9.27B total, 2B active (MoE) | Moondream License 1.0 (custom) | [card](https://huggingface.co/moondream/moondream3.1-9B-A2B), [licence](https://moondream.ai/license) |
| Florence-2 base / large | 0.23 / 0.77B | MIT | [card](https://huggingface.co/florence-community/Florence-2-large) |
| LFM2.5-VL 450M / 1.6B | 0.45 / 1.60B | LFM 1.0 (custom) | [450M](https://huggingface.co/LiquidAI/LFM2.5-VL-450M), [1.6B](https://huggingface.co/LiquidAI/LFM2.5-VL-1.6B) |
| Molmo2-4B / MolmoPoint-Vid-4B | 4.85 / 4.86B | Apache 2.0 weights, with data caveat below | [Molmo2](https://huggingface.co/allenai/Molmo2-4B), [MolmoPoint-Vid](https://huggingface.co/allenai/MolmoPoint-Vid-4B) |
| Falcon Perception | 0.63B | Apache 2.0 | [card](https://huggingface.co/tiiuae/Falcon-Perception) |
| LocateAnything-3B | 3.83B | NVIDIA licence (custom) | [card](https://huggingface.co/nvidia/LocateAnything-3B) |
| PaliGemma 2 3B | 3.04B | Gemma licence (custom, gated) | [card](https://huggingface.co/google/paligemma2-3b-pt-896), [blog](https://huggingface.co/blog/paligemma2) |
| Grounding DINO tiny | 0.17B | Apache 2.0 | [card](https://huggingface.co/IDEA-Research/grounding-dino-tiny) |
| OWLv2 base | 0.15B | Apache 2.0 | [card](https://huggingface.co/google/owlv2-base-patch16-ensemble) |

- LFM 1.0: commercial use is licensed only below USD 10,000,000 annual revenue. — [LICENSE](https://huggingface.co/LiquidAI/LFM2.5-VL-450M/raw/main/LICENSE)
- Moondream License: commercial use allowed; no "General-Purpose Hosted Model Service" without a separate licence; domain-specific products allowed; fine-tunes inherit the restriction. — [licence](https://moondream.ai/license)
- Molmo2: Apache 2.0, "intended for research and educational use", trained on third-party datasets "subject to academic and non-commercial research use only". — [card](https://huggingface.co/allenai/Molmo2-4B)
- ReadPoint-0.8B/2B (NAVER, Nov 2026; pointing adapters for Qwen3.5) are reported CC BY-NC 4.0, so non-commercial. Licence seen only in a search summary; check the model cards. — [repo](https://github.com/naver-ai/ReadPoint), [paper](https://arxiv.org/abs/2611.38866)

### Inferences
- Clean permissive set: Qwen3.5, Gemma 4, SmolVLM2, Florence-2, Falcon Perception, Moondream 2, Grounding DINO, OWLv2.

### Gaps
- Moondream 0.5B: no current model card found or checked; the 3.1 page lists no 0.5B variant ([page](https://moondream.ai/models/moondream_3-1_9B_A2B)). Verify before relying on the user's "0.5B" claim.
- "Molmo 3 4B" is reported as Apache 2.0, research/education intent, via secondary sources only ([Ai2 page](https://allenai.org/molmo), [TechTimes](https://techtimes.com/articles/332229/20261205/ai2-molmo-3-vision-model-beats-gemini-4-argon-depth-own-tests-code-not-yet-posted.htm)). Card not checked.
- RAM figures in the user's table (e.g. Gemma E2B 1.5-2.6 GB) not verified.

## 2. Point/detect output, coordinates, resolution, pixels per object

### Takeaway
Token cells are 28-64 px at model input resolution, so a 10-30 px hole is usually smaller than one token. Tiling/cropping so holes are not downscaled matters more than which model is chosen.

### Cited Findings
| Model | Native output | Input resolution / patching |
|---|---|---|
| Qwen3.5 / Qwen3-VL | boxes (and points) on 0-1000 grid; convention from secondary sources ([arXiv 2612.03683](https://arxiv.org/pdf/2612.03683), [example fine-tune](https://huggingface.co/royguw/ft_qwen3_5), [ReadPoint abstract](https://arxiv.org/abs/2611.38866)) | patch 16, merge 2 (32 px/token); pixels from 65,536 to 16,777,216 ([config](https://huggingface.co/Qwen/Qwen3.5-2B/raw/main/preprocessor_config.json)) |
| Gemma 4 E2B/E4B | `box_2d` = [y1,x1,y2,x2] on 1000x1000 ([docs](https://ai.google.dev/gemma/docs/capabilities/vision/image)); card also lists pointing ([card](https://huggingface.co/google/gemma-4-E2B-it)) | patch 16, 3x3 pooling (48 px/token); default 280 tokens ([config](https://huggingface.co/google/gemma-4-E2B-it/raw/main/processor_config.json)); budgets 70/140/280/560/1120 ([card](https://huggingface.co/google/gemma-4-E2B-it)) |
| Moondream 2 | `point()` and `detect()` ([card](https://huggingface.co/vikhyatk/moondream2)) | patch 14, crop 378, max 12 crops ([config.py](https://huggingface.co/vikhyatk/moondream2/raw/main/config.py)) |
| Moondream 3.1 | point, detect, segment; coords normalized 0-1 | up to 4096 px long edge; tiles 384-1024 px, max 12 crops; 1024 px suggested for point/detect ([page](https://moondream.ai/models/moondream_3-1_9B_A2B)) |
| Florence-2 | `<OD>`, phrase grounding, region proposal; boxes as `<loc_0..999>` tokens, no point task listed ([card](https://huggingface.co/florence-community/Florence-2-large), [processor code](https://huggingface.co/microsoft/Florence-2-large/raw/main/processing_florence2.py)) | fixed 768x768, 577 image tokens ([config](https://huggingface.co/florence-community/Florence-2-large/raw/main/preprocessor_config.json)) |
| LFM2.5-VL | JSON boxes [x1,y1,x2,y2] in 0-1; no pointing documented ([card](https://huggingface.co/LiquidAI/LFM2.5-VL-450M)) | 512x512 tiles plus thumbnail ([card](https://huggingface.co/LiquidAI/LFM2.5-VL-450M)); patch 16, downsample 2, max 10 tiles, max 256 tokens ([config](https://huggingface.co/LiquidAI/LFM2.5-VL-450M/raw/main/processor_config.json)) |
| SmolVLM2 | no detection/pointing documented ([card](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct)) | 2.2B: long edge 1536, tiles 384, 81 tokens/tile ([config](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct/raw/main/preprocessor_config.json)); 500M/256M: long edge 2048, tiles 512, 64 tokens/tile ([config](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct/raw/main/preprocessor_config.json)) |
| Molmo2 / MolmoPoint | points; Molmo2 as text coords, MolmoPoint as grounding tokens ([Molmo2](https://huggingface.co/allenai/Molmo2-4B), [MolmoPoint](https://huggingface.co/allenai/MolmoPoint-Vid-4B)) | patch 14, 2x2 pooling, 378 crops, max 8 ([config](https://huggingface.co/allenai/Molmo2-4B/raw/main/preprocessor_config.json)) |
| Falcon Perception | per instance: centre xy (0-1), size hw, mask ([card](https://huggingface.co/tiiuae/Falcon-Perception)) | patch 16 ([config](https://huggingface.co/tiiuae/Falcon-Perception/raw/main/config.json)); default max side 1024, configurable parameter `max_dimension` ([card](https://huggingface.co/tiiuae/Falcon-Perception)) |
| PaliGemma 2 | `detect {thing}` prompt, `<loc0000..1023>` tokens ([big_vision README](https://github.com/google-research/big_vision/blob/main/big_vision/configs/proj/paligemma/README.md)) | 224 / 448 / 896 px ([blog](https://huggingface.co/blog/paligemma2)) |
| LocateAnything-3B | boxes/grounding ([project](https://research.nvidia.com/labs/lpr/locate-anything/)) | patch 14, merge 2, up to 25,600 patches ([config](https://huggingface.co/nvidia/LocateAnything-3B/raw/main/preprocessor_config.json)) |
| Grounding DINO tiny | text-prompted boxes | short edge 800, long 1333 ([config](https://huggingface.co/IDEA-Research/grounding-dino-tiny/raw/main/preprocessor_config.json)) |
| OWLv2 base | text- or image-guided boxes ([docs](https://huggingface.co/docs/transformers/model_doc/owlv2)) | 960x960, padded ([config](https://huggingface.co/google/owlv2-base-patch16-ensemble/raw/main/preprocessor_config.json)) |

- Falcon Perception's card targets dense grounding; RL revision `19-08-2026` added for recall in crowded scenes. It is not a general assistant. — [card](https://huggingface.co/tiiuae/Falcon-Perception)

### Inferences
- Token cell = patch x merge: Qwen/LFM 32 px, Gemma 48 px, Molmo2 28 px, SmolVLM2 about 43 px (2.2B, 384/9) or 64 px (256M/500M, 512/8). A 10-30 px hole is 0.3-0.9 of a Qwen cell if not downscaled.
- Gemma at default 280 tokens is about 280 x 48^2 = 0.65 MP; at 1120 about 2.6 MP. A larger photo is downscaled.
- Example: 4000 px wide photo into Florence-2 (768) shrinks a 10-30 px hole to about 2-6 px. Qwen (up to 16.7 MP) can keep native size but CPU cost grows with token count (about 1000 tokens per MP).
- Output quantization on a 0-1000 grid over a 4000 px image is 4 px per step; over a 1000 px tile it is 1 px.
- OWLv2 image-guided mode (give a crop of a hole as the query) fits this task without training.
- SmolVLM2 is a poor fit: no native localisation output.

### Gaps
- No benchmark found for any of these on holes or 10-30 px objects specifically. Must measure on own images.
- Molmo2/Moondream 2 exact coordinate scale not confirmed from card text (Molmo2 card regex parses integer point strings).
- Grounding DINO/OWLv2 accuracy on tiny objects: not found.

## 3. Multi-image (before/after)

### Takeaway
Qwen, Gemma 4, SmolVLM2, Molmo2 and LFM2.5-VL-1.6B handle multiple images; Florence-2 and detectors are single-image, and Moondream 3.1 takes one image per call.

### Cited Findings
- SmolVLM2: interleaved multi-image supported, 12.3% of training data. — [card](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct)
- Molmo2: image, video and multi-image understanding and grounding; has a multi-image pointing dataset. — [card](https://huggingface.co/allenai/Molmo2-4B)
- LFM2.5-VL-1.6B: improved multi-image results. — [card](https://huggingface.co/LiquidAI/LFM2.5-VL-1.6B)
- Gemma 4: text and images freely interleaved in one prompt. — [card](https://huggingface.co/google/gemma-4-E2B-it)
- Qwen3-VL card mentions multi-image scenarios. — [card](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct)
- Moondream 3.1: each call takes one image; multi-frame reasoning experimental. — [page](https://moondream.ai/models/moondream_3-1_9B_A2B)

### Inferences
- For before/after, run a detector on each image and match points in code; this needs no multi-image model and is more precise than asking a small VLM to diff.

### Gaps
- No evidence found on small-change "spot the new hole" accuracy for any small VLM.
- Multi-image for the 450M LFM and Qwen3.5 small not stated explicitly on the fetched card text.

## 4. Fine-tuning for one small-object class; CPU offline

### Takeaway
All VLM candidates need a GPU for practical fine-tuning (infer on CPU afterwards). Qwen3.5, LFM2.5-VL and PaliGemma 2 have the easiest documented LoRA paths.

### Cited Findings
- LFM2.5-VL: official LoRA SFT notebooks (Unsloth, TRL). — [card](https://huggingface.co/LiquidAI/LFM2.5-VL-1.6B)
- SmolVLM2: official fine-tuning notebook. — [notebook](https://github.com/huggingface/smollm/blob/main/vision/finetuning/Smol_VLM_FT.ipynb)
- PaliGemma 2: fine-tune script and notebook with LoRA/QLoRA. — [blog](https://huggingface.co/blog/paligemma2)
- ReadPoint: across 12 VLMs up to 4B, fine-tuned coordinate-probability read beat fine-tuned point generation by 1.9-4.4 points; off the shelf it is 2.4-2.8x faster for Qwen3.5; tested on Raspberry Pi 5 with the 0.8B. — [paper](https://arxiv.org/abs/2611.38866)
- A related paper reports Qwen3.5-2B keeps pointing accuracy under cheap speed post-training while Gemma 4 E2B loses 3.5 points (search summary only). — [arXiv 2612.06627](https://arxiv.org/pdf/2612.06627)
- MolmoPoint HF checkpoints do not support training; use the GitHub code. — [card](https://huggingface.co/allenai/MolmoPoint-Vid-4B)
- Moondream fine-tuning is offered through Moondream's hosted service; the 3.1 page gives no local tooling. — [page](https://moondream.ai/models/moondream_3-1_9B_A2B)
- Grounding DINO: fine-tuning via third-party Open-GroundingDino. — [repo](https://github.com/longzw1997/Open-GroundingDino)
- llama.cpp multimodal lists GGUFs for SmolVLM2 (all three), Moondream2 (20250414), Gemma 4 E2B/E4B (and Qwen2/2.5-VL). — [docs](https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md)
- LFM2.5-VL ships official GGUF "optimized for CPU inference". — [card](https://huggingface.co/LiquidAI/LFM2.5-VL-450M)

### Inferences
- Suggested try order (offline CPU, permissive): (1) Qwen3.5-0.8B, then 2B, zero-shot pointing on tiles; (2) Falcon Perception (0.6B, built for dense many-instance grounding); (3) OWLv2 image-guided as non-VLM baseline. Moondream 2 is an easy fourth with `point()`.
- For a single small-object class, a tiled conventional detector or classical CV (threshold/blob/Hough) is likely faster and more accurate on an old CPU than any VLM. Test this baseline first. This is judgement, not a cited result.

### Gaps
- No comparable CPU latency numbers found for any candidate; time them on the target laptop.
- llama.cpp support for Qwen3.5 and Falcon Perception, and coordinate correctness under GGUF, not verified (the fetched multimodal doc list does not name Qwen3.5).
- Fine-tuning docs for Florence-2, OWLv2, Qwen3.5, Gemma 4 and Falcon Perception were not fetched.
- Conventional closed-set detectors (e.g. RF-DETR, YOLO family) and their licences not researched.
