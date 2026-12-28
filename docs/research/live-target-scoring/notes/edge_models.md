# Small on-device models and tooling for detecting new holes on a paper target (offline laptop, CPU), as of late 2026

## Which small models fit (size, CPU latency, small-object ability, licence)?

### Takeaway
Several permissively licensed detectors (D-FINE-N/S, DEIMv2 tiny variants, RF-DETR Nano-Large, NanoDet-Plus, PicoDet, YOLOX) are small enough for a laptop CPU at one shot at a time. Ultralytics YOLO (v8/11/26) is AGPL-3.0 or paid, although most published bullet-hole work uses it.

### Cited Findings
Figures are vendor-reported on COCO. Hardware differs per row, so latencies are not comparable with each other.

| Model | Input | Params | COCO AP50:95 | Reported latency | Licence | Source |
|---|---|---|---|---|---|---|
| PicoDet-XS | 320 / 416 | 0.70M | 23.5 / 26.2 | 3.9 / 6.1 ms CPU (i7-10750H, MKLDNN, 12 threads, Paddle Inference) | Apache-2.0 (repo) | [PicoDet](https://github.com/PaddlePaddle/PaddleDetection/blob/release/2.8/configs/picodet/README_en.md), [licence](https://github.com/PaddlePaddle/PaddleDetection) |
| PicoDet-S | 320 / 416 | 1.18M | 29.1 / 32.5 | 4.8 / 6.6 ms, same setup | Apache-2.0 | same |
| NanoDet-Plus-m | 320 / 416 | 1.17M | 27.0 / 30.4 | 5.25 / 8.32 ms CPU (i7-8700, OpenVINO) | Apache-2.0 | [NanoDet](https://github.com/RangiLyu/nanodet) |
| NanoDet-Plus-m-1.5x | 320 / 416 | 2.44M | 29.9 / 34.1 | 7.21 / 11.50 ms, same setup | Apache-2.0 | same |
| D-FINE-N | 640 | 4M | 42.8 | 2.12 ms on T4 GPU (TensorRT, fp16); no CPU figure | Apache-2.0 | [D-FINE](https://github.com/Peterande/D-FINE) |
| D-FINE-S | 640 | 10M | 48.5 (AP_S 29.1) | 3.49 ms T4 | Apache-2.0 | [D-FINE](https://github.com/Peterande/D-FINE), AP_S from [DEIMv2 paper](https://arxiv.org/html/2509.20787v3) |
| DEIMv2 Atto / Femto | n/a | ~0.5M / ~1.0M | 23.8 / 31.0 | not collected | see note below | [DEIMv2](https://github.com/Intellindust-AI-Lab/DEIMv2) |
| DEIMv2-Nano | 640 | 3.6M | 43.0 | not collected | see note below | [DEIMv2 paper](https://arxiv.org/html/2509.20787v3) |
| RF-DETR Nano | 384 | 30.5M | 48.4 | 2.3 ms T4 | Apache-2.0 | [RF-DETR](https://github.com/roboflow/rf-detr) |
| RF-DETR Small | 512 | 32.1M | 53.0 | 3.5 ms T4 | Apache-2.0 | same |
| RF-DETR Atto/Femto/Pico | 380-560 | 7.4-8.4M | 30.5-41.6 | 1.0-1.7 ms T4 | **PML 1.0, not Apache** (commercial self-hosting needs Enterprise) | same |
| RF-DETR Seg-Nano | 312 | 33.6M | 40.3 | 3.4 ms T4 | Apache-2.0 | same |
| YOLO26n | 640 | 2.4M | 40.9 (40.1 NMS-free) | 5.49 ms CPU ONNX Runtime (8 AMD EPYC 9655 cores) | **AGPL-3.0** or Enterprise | [YOLO26 docs](https://docs.ultralytics.com/models/yolo26/) |

- Ultralytics states that models trained on your own data are AGPL-3.0 by default, and that closed or private internal tools, including exported models, need an Enterprise licence. — [YOLO26 docs](https://docs.ultralytics.com/models/yolo26/)
- YOLO26 adds small-target-aware label assignment (STAL) and ships a P2-head YAML for small objects; no pretrained P2 weights are released. — [YOLO26 docs](https://docs.ultralytics.com/models/yolo26/)
- D-FINE warns that Objects365-pretrained checkpoints may carry Objects365 dataset terms and should not be assumed commercially cleared. — [D-FINE](https://github.com/Peterande/D-FINE)
- DEIMv2 licence: GitHub's licence API returns NOASSERTION (non-standard licence file) — [DEIMv2 repo](https://github.com/Intellindust-AI-Lab/DEIMv2); a third-party repackaging says Apache-2.0 — [LibreDEIMv2femto](https://huggingface.co/LibreYOLO/LibreDEIMv2femto). **Read the LICENSE file before use.**
- DEIMv2 authors say small-object detection remains a challenge across scales; DEIMv2-S scores AP_S 31.4 vs DEIM-S 30.4. — [DEIMv2 paper](https://arxiv.org/html/2509.20787v3)
- YOLOX and RT-DETR repos are Apache-2.0. — [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX), [RT-DETR](https://github.com/lyuwenyu/RT-DETR)
- SAHI (tiled inference and tiled fine-tuning for small objects) is MIT; its paper reports +5.1 to +6.8 AP on aerial datasets. — [SAHI repo](https://github.com/obss/SAHI), [paper](https://arxiv.org/abs/2202.06934)
- D-FINE supports custom COCO-format fine-tuning and ONNX export. — [D-FINE](https://github.com/Peterande/D-FINE)
- Lightweight siamese change-detection nets exist (e.g. ChangeRWKV tiny, 4.7M params; LSNet; LEDGNet, which claims good small-change recognition), evaluated mainly on remote sensing. — [LEDGNet](https://isprs-annals.copernicus.org/articles/XI-3-2026/133/2026/isprs-annals-XI-3-2026-133-2026.pdf), [LSNet](https://arxiv.org/pdf/2201.09156v1.pdf) (search snippets only)

### Inferences
- With one shot at a time, a budget of hundreds of ms per frame is likely acceptable, so every model above is probably fast enough on a modern laptop CPU. GPU latencies above do not predict CPU latency; benchmark the two or three candidates.
- Input resolution matters more than model family. Illustration with assumed sizes: a 9 mm hole on a 500 mm wide field resized to 640 px is about 11.5 px; a 4.5 mm hole is about 6 px. Crop/rectify to the target first, then run at native resolution or tiled.
- COCO AP is a weak predictor for a single-class, fixed-geometry hole task. Licence, ONNX exportability and small-crop behaviour should drive the choice. D-FINE-N/S (or RF-DETR Nano) is a sensible permissive baseline; a tiny heatmap/keypoint CNN fed a two-channel before/after crop is a sensible custom option, since score depends on the hole centre.
- A heatmap or segmentation head gives centre/edge directly; box detectors give the centre only approximately.

### Gaps
- No CPU latency found for D-FINE, DEIMv2 or RF-DETR.
- No benchmark of any of these on bullet/pellet holes under one common protocol.
- No off-the-shelf tiny heatmap/keypoint or change-detection model for holes was found.
- LiteRT/TFLite export per detector was not checked.

## Which runtimes?

### Takeaway
ONNX Runtime (MIT), with its OpenVINO execution provider on Intel hardware, is the lowest-friction offline path from any of these trainers; from Rust, use `ort`.

### Cited Findings
- Licences (GitHub licence API): [ONNX Runtime](https://github.com/microsoft/onnxruntime) MIT; [OpenVINO](https://github.com/openvinotoolkit/openvino) Apache-2.0; [LiteRT](https://github.com/google-ai-edge/LiteRT) Apache-2.0; [candle](https://github.com/huggingface/candle) Apache-2.0; [ort](https://github.com/pykeio/ort) Apache-2.0 (API result; the crate is commonly dual MIT/Apache, not verified here); [OpenCV](https://github.com/opencv/opencv) Apache-2.0.
- `ort` is a Rust wrapper for ONNX Runtime with an OpenVINO execution provider (Intel CPU/GPU/NPU); 2.0 was still a release candidate (rc.12) in the indexed docs. — [docs.rs ort](https://docs.rs/crate/ort)
- `ort` also offers pure-Rust alternative backends, including `ort-candle`. — [docs.rs ort](https://docs.rs/crate/ort)
- Intel's `openvino-rs` provides Rust bindings but needs a local OpenVINO install. — [openvino-rs](https://github.com/intel/openvino-rs)
- anomalib (Apache-2.0) exports to ONNX and OpenVINO. — [anomalib docs](https://anomalib.readthedocs.io/en/v1/markdown/guides/reference/deploy/index.html), [repo](https://github.com/open-edge-platform/anomalib)

### Inferences
- candle would mean reimplementing or porting model architectures; little benefit over `ort` unless a pure-Rust binary is a requirement.
- Python prototype with `onnxruntime` or `openvino` is the shortest path; the same ONNX file carries over to `ort` later.

### Gaps
- No current head-to-head CPU benchmark of ONNX Runtime vs OpenVINO vs LiteRT vs candle for these detectors was found.

## Public datasets and pretrained hole detectors?

### Takeaway
Public data is small, hobby-grade and of uneven licensing. The best reported figure found is 97.0% mAP50 (only 63.3% mAP50-95) for YOLOv8 in a rifle-zeroing preprint; no ready-to-trust permissive pretrained hole detector was found.

### Cited Findings
- Belcher et al. (West Point, arXiv 2601.17062, Jan 2026): data = 280+ range images, 1,243 labelled images from Butt et al., 33 two-iteration sequences (22 pencil-drawn, 11 live-fire). YOLOv8: hole 97.0% mAP50 / 63.3% mAP50-95; firing-iteration assignment 88.8%; **full pipeline 40.3%**; segmentation 72.9% (320/439). Train/test split and input resolution not reported; tight groups listed as a challenge with no dedicated method. — [paper](https://arxiv.org/html/2601.17062v1)
- Roboflow Universe hosts many bullet-hole sets, e.g. [perbakinsam](https://universe.roboflow.com/perbakinsam/bullet-hole-object-detection-2cat5) (listed CC BY 4.0 in search snippet), [andrew-crook/bullet-holes](https://universe.roboflow.com/andrew-crook/bullet-holes), [bulletfromagun](https://universe.roboflow.com/bulletfromagun/bullet-from-a-gun) (one class, `bullet_hole`), [bullet-holes-ext](https://universe.roboflow.com/anastasis-papanagnou-zcqkl/bullet-holes-ext/dataset/1). Pages refused automated fetch (403), so counts, licences and quality are unverified.
- Kaggle has a labelled target-paper set for YOLO; count and licence not retrievable. — [Yolo_Shot_Datasets_with_Annots](https://www.kaggle.com/datasets/pfrmusic/yolo-shot-datasets-with-annots/data)
- A shooting-card study compares YOLOv8 and Detectron2, with about 40% generated data built from roughly 60 real hole cutouts (search summary only; page returned 403). — [ResearchGate](https://www.researchgate.net/publication/376750078_Application_of_YOLOv8_and_Detectron2_for_Bullet_Hole_Detection_and_Score_Calculation_from_Shooting_Cards)
- [target-ml](https://github.com/janmaciazek98-cell/target-ml): OpenGL synthetic generator + YOLO + Android inference; no metrics, data volume or licence shown.
- A Scientific Data descriptor of bullet impact images at multiple angles exists per search (crime-scene trajectory focus); page returned 503, so size, surfaces and licence are unverified. — [s41597-026-08657-3](https://www.nature.com/articles/s41597-026-08657-3)
- An improved RT-DETR bullet-hole detector was presented in late 2025; not opened. — [IEEE 11257678](https://ieeexplore.ieee.org/document/11257678/)

### Inferences
- The gap between mAP50 (97.0) and mAP50-95 (63.3) indicates loose localisation, which matters for ring scoring.
- External images (firearm calibres, other paper, other cameras) are pretraining material, not an acceptance test. Keep the project's own photos as test data.
- Datasets built with Ultralytics tooling are usable with other trainers; the dataset licence, not the export format, decides reuse. Check each one.

### Gaps
- Licence and location of the Butt et al. dataset not established.
- No published accuracy for air-pellet holes on precision targets was found.

## How much labelled data, synthetic generation, labelling tools?

### Takeaway
No study gives a reliable image count for this task. About a dozen photos is enough to test classical methods and build a synthetic generator, not to train and validate a detector on real data alone.

### Cited Findings
- Published hole work used on the order of a thousand-plus labelled images (1,243 external plus own). — [Belcher et al.](https://arxiv.org/html/2601.17062v1)
- The same paper synthesised firing sequences by deleting holes from images. — [Belcher et al.](https://arxiv.org/html/2601.17062v1)
- Copy-paste oversampling of small objects improves small-object detection. — [Kisantal et al.](https://arxiv.org/pdf/1902.07296)
- Synthetic plus copy-paste gave up to +21.9% over a few-shot baseline at 1-10 shots (natural-object datasets, not defects). — [Lin et al.](https://arxiv.org/abs/2303.13221)
- An AAAI study summary: a few real images beat a few synthetic ones; synthetic helps more as volume scales. — [AAAI 42180](https://ojs.aaai.org/index.php/AAAI/article/download/42180/46141) (snippet only)
- Labelling tools: [CVAT](https://github.com/cvat-ai/cvat) MIT; [Label Studio](https://github.com/HumanSignal/label-studio) Apache-2.0; [X-AnyLabeling](https://github.com/CVHub520/X-AnyLabeling) GPL-3.0, desktop, offline single workstation (some README copies also mention a commercial licence for company use; check).

### Inferences
- Plan: take clean-target photos, composite hole cutouts from real photos (random position, rotation, lighting, blur, perspective, moire if a screen is filmed), giving unlimited before/after pairs with exact centres. A rule-of-thumb starting point, not from literature: several hundred real labelled holes for fine-tuning and a separate held-out real set of 100+ shots for any accuracy claim.
- The one-shot-at-a-time workflow yields labels cheaply: each confirmed shot is a before/after pair with one hole. Log every operator correction from day one.
- Synthetic overlaps (hole on hole) can be generated, but real overlap appearance (torn paper) will differ.

### Gaps
- No task-specific learning curve (images vs accuracy) found.

## Learned models vs frame differencing; are small VLMs useful?

### Takeaway
For a fixed camera, clean target and one shot at a time, registered frame differencing is the right first baseline and needs no training data; learned models earn their place on handheld/TV-feed input, lighting or registration drift, and as a verifier on the difference blob. Small VLMs are not a credible hole detector or scorer on current evidence.

### Cited Findings
- Patent literature describes align-then-subtract, with histogram matching so lighting changes are not read as holes, and detection restricted to difference zones to save compute (check patent status before copying a claimed method). — [US 10443981](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10443981), [US 11047648](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11047648)
- Residual misregistration is a known failure source in change detection and is addressed by local co-registration adjustment (remote sensing). — [Theiler & Wohlberg](https://public.lanl.gov/jt/Papers/optreg-tgars-2011.pdf)
- A learned detect-then-match pipeline (ORB perspective correction, YOLOv8, IoU matching) reached 40.3% end to end as errors compounded across stages; it did not compare against differencing. — [Belcher et al.](https://arxiv.org/html/2601.17062v1)
- VLMs still fail at simple object counting, a mix of perception limits and under-use of visual evidence. — [COUNTINGTRICKS, arXiv 2604.10039](https://arxiv.org/abs/2604.10039); counting degrades as object count rises — [arXiv 2511.17722](https://arxiv.org/html/2511.17722v3)
- SmolVLM2 (256M/500M/2.2B params, Apache-2.0) lists VQA, captioning and OCR, with no documented pointing/detection mode. — [HF model card](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct), [Roboflow](https://roboflow.com/model/smolvlm2)
- Moondream 2 (~1.9-2B params, Apache-2.0) has `detect` and `point` modes; CPU inference is described as slow (lower-quality source). — [dev.co](https://dev.co/ai/llms/moondream2)

### Inferences
- Differencing wins: stable camera, clean target, new hole on intact paper or over printed rings; deterministic, explainable, no data.
- Differencing is weak: hole inside or overlapping an earlier hole (little pixel change), camera bump, auto-exposure/focus changes, hand or shadow in view, TV feed with moire/scan lines/overlays/compression, retrieved-vs-mounted target with different backing.
- Learned helps: classifying candidate blobs (hole / shadow / insect / glare / patch), locating holes in a single image with no reference, estimating centre of a torn or partial hole. It will not recover information absent from the pixels, as in a shot passing cleanly through an existing hole; that needs operator input or a "preliminary" flag.
- Suggested ladder: (1) homography registration + photometric normalisation + difference + blob/circle fit; (2) small CNN verifier/centre regressor on the crop (tens of k params to a few M), trained on synthetic + logged shots; (3) full detector (D-FINE-N/S or RF-DETR Nano) only if (1)-(2) fail on real feeds; anomalib-style anomaly detection is a fallback when only clean-target images exist.
- VLMs: at most an offline pre-labelling aid; even there a classical difference mask is likely better.

### Gaps
- No direct published comparison of differencing vs learned detection for bullet holes.
- No test of any small VLM on tiny holes.
- No evidence on detecting holes from a camera pointed at a TV showing the target.
