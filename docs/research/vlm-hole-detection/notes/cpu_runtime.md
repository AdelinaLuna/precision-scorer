# CPU-only offline runtime for small VLMs on older x86 laptops (checked 2026-12-28)

## Runtime support and pointing/detection output

### Takeaway
llama.cpp (GGUF + mmproj) is the broadest CPU route: SmolVLM2, Moondream2, Gemma 4 E2B/E4B are listed officially, and LFM2.5-VL and Qwen3.5 have GGUFs. Florence-2 and Moondream's `detect()`/`point()` methods are best run through `transformers`.

### Cited Findings
- llama.cpp multimodal docs list SmolVLM and SmolVLM2 (256M, 500M, 2.2B), Qwen2-VL, Qwen2.5-VL, Moondream2 (20250414), Gemma 4 (E2B, E4B, 26B, 31B), InternVL. Run with `llama-mtmd-cli`, `llama-cli` or `llama-server` and `-hf ggml-org/<repo>`. The list as fetched does not include Qwen3-VL, Qwen3.5, LFM2-VL or Florence-2 — [llama.cpp multimodal.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/multimodal.md)
- LFM2.5-VL-450M has official GGUF and ONNX repos. License shown: `lfm1.0` — [model card](https://huggingface.co/LiquidAI/LFM2.5-VL-450M)
- LFM2.5-VL-450M detection is prompt-based: "Detect all instances of: {query}. Response must be a JSON array:" + `[{"label": ..., "bbox": [x1, y1, x2, y2]}, ...]` + "Coordinates are normalized to [0,1]." — [model card](https://huggingface.co/LiquidAI/LFM2.5-VL-450M)
- Liquid's llama.cpp page now documents LFM3-VL-2B (`LiquidAI/LFM3-VL-2B-GGUF:Q4_0`, projector `mmproj-LFM3-VL-2B-Q8_0.gguf`), a newer generation than the candidate LFM2-VL — [Liquid docs](https://docs.liquid.ai/deployment/on-device/llama-cpp.md)
- OpenVINO GenAI VLM list includes Qwen2-VL, Qwen2.5-VL, Qwen3-VL, Qwen3.5/3.6/3.8, Gemma 3/3n/4, LFM3VL, MiniCPM, InternVL, LLaVA. SmolVLM, Florence-2, Moondream and LFM2-VL are not listed — [OpenVINO GenAI supported models](https://openvinotoolkit.github.io/openvino.genai/docs/supported-models/)
- Florence-2 is native in `transformers` (`Florence2ForConditionalGeneration`, `florence-community/Florence-2-base`, task prompt `<OD>`, parsed by `post_process_generation`) — [transformers Florence-2 docs](https://huggingface.co/docs/transformers/main/en/model_doc/florence2)
- Florence-2 task prompts with boxes: `<OD>`, `<DENSE_REGION_CAPTION>`, `<REGION_PROPOSAL>`, `<CAPTION_TO_PHRASE_GROUNDING>` (needs text), `<OCR_WITH_REGION>` — [model card](https://huggingface.co/microsoft/Florence-2-base)
- The older `trust_remote_code` Florence-2 path broke between transformers 4.49.0 and 4.50.0 — [transformers issue 36886](https://github.com/huggingface/transformers/issues/36886)
- Moondream2 via `transformers` (`trust_remote_code=True`, `revision="2025-06-21"`) exposes `model.detect(image, "face")["objects"]` and `model.point(image, "person")["points"]` — [model card](https://huggingface.co/vikhyatk/moondream2)
- A user asked how to use Moondream's point function with llama.cpp/llamafile; the search showed no answer — [discussion](https://huggingface.co/cjpais/moondream2-llamafile/discussions/1)
- An old llama.cpp report: moondream2 spatial answers much worse than the Python reference — [issue 8037](https://github.com/ggml-org/llama.cpp/issues/8037) (2024; current status not checked)
- llama.cpp Qwen-VL loader warns that grounding needs at least 1024 image tokens (`--image-min-tokens 1024`) (secondhand, search summary) — [post](https://pub.towardsai.net/5ead7fa65c90); related report "Qwen2.5-VL-7B returns extremely inaccurate bbox coordinates" (title only) — [issue 16822](https://github.com/ggml-org/llama.cpp/pull/16822)
- Ollama and Qwen3.5 GGUF: Unsloth's guide said no Qwen3.5 GGUF worked in Ollama because of the separate mmproj — [Unsloth](https://unsloth.ai/docs/models/qwen3.5). Another page says an Ollama `qwen3.5:0.8b` tag exists — [zimaspace](https://shop.zimaspace.com/pages/qwen3-5-0-8b-hardware-requirements). Conflict unresolved.
- Florence-2 and Moondream have ONNX/OpenVINO conversion material: [OpenVINO Florence-2 notebook](https://docs.openvino.ai/2024/notebooks/florence2-with-output.html), [onnx-community Florence-2](https://huggingface.co/onnx-community/Florence-2-large-ft)

### Inferences
- Models that write coordinates as plain text (LFM2.5-VL, Qwen) should give boxes in any runtime that runs them; parsing and rescaling are your code. Accuracy can differ between llama.cpp and transformers (image resizing, token budget).
- Moondream's `detect`/`point` are methods of its own Python code, so a plain llama.cpp prompt probably does not reproduce them. Not confirmed either way.
- Florence-2 is absent from the llama.cpp list, so treat it as not GGUF-runnable.

### Gaps
- Gemma 4 pointing/detection quality and output format in any runtime: not researched.
- LFM2-VL (not 2.5) in llama.cpp/Ollama and its box output: not confirmed.
- ONNX Runtime support was not verified per model for SmolVLM2, Qwen, Gemma, Moondream.

## CPU latency per image and RAM

### Takeaway
No reliable per-image CPU figure was found for any candidate on an older x86 laptop. Image-encode time and RAM must be measured on the target machine.

### Cited Findings
Per candidate:
- SmolVLM2: no CPU figure found. Paper gives GPU only (VRAM 0.8 GB for 256M, 1.2 GB for 500M, single image) — [SmolVLM paper](https://arxiv.org/pdf/2504.05299). File sizes for 500M: model Q8_0 437 MB, mmproj Q8_0 109 MB (f16: 820 MB + 199 MB) — [GGUF repo](https://huggingface.co/ggml-org/SmolVLM2-500M-Video-Instruct-GGUF/tree/main)
- LFM2.5-VL-450M: 637 ms at 256x256 and 944 ms at 512x512 on Ryzen AI Max+ 395, Q4_0. CPU vs GPU/NPU not stated; secondary coverage; no encode/generate split — [MarkTechPost](https://www.marktechpost.com/2026/04/11/liquid-ai-releases-lfm2-5-vl-450m-a-450m-parameter-vision-language-model-with-bounding-box-prediction-multilingual-support-and-sub-250ms-edge-inference/). Official card has no latency or RAM figures — [card](https://huggingface.co/LiquidAI/LFM2.5-VL-450M)
- Moondream2: no CPU figure found. ggml-org GGUF is f16 only: text 2.84 GB + mmproj 910 MB (3.75 GB total) — [repo](https://huggingface.co/ggml-org/moondream2-20250414-GGUF/tree/main). A user describes original Moondream 2 on llama.cpp as "works, albeit slow" — [issue 312](https://github.com/m87-labs/moondream/issues/312)
- Florence-2: no measured CPU figure. One wrapper's docs estimate 1-3 s for DETAILED_CAPTION at 768x768 on a modern Xeon/Ryzen (self-described order-of-magnitude, not a benchmark) — [docs](https://docs.curiosity.ai/florence2-sharp/advanced/performance)
- Qwen3.5: no CPU figure for 0.8B/2B/4B vision. Sizes: 0.8B Q4_K_M about 0.53 GB, Q8_0 0.81 GB, plus about 0.20 GB F16 projector — [zimaspace](https://shop.zimaspace.com/pages/qwen3-5-0-8b-hardware-requirements); 2B Q4_K_M 1.28 GB, Q8_0 2.01 GB — [JilapiAi](https://huggingface.co/JilapiAi/Qwen-3.5-All-Devices-GGUF)
- Qwen3-VL small: no CPU figure found.
- Gemma 4 E2B (LiteRT-LM, text generation only, no image-encode time) — [Google](https://developers.google.com/edge/litert-lm/models/gemma-4):

| Hardware | Prefill tok/s | Decode tok/s | TTFT s | Peak CPU memory MB |
|---|---|---|---|---|
| Intel Lunar Lake, Windows | 435 | 30 | 2.4 | 3505 |
| Linux Arm 2.3/2.8 GHz | 260 | 35 | 4.0 | 1628 |
| Raspberry Pi 5 16GB | 133 | 8 | 7.8 | 1546 |

- Gemma 4 E2B on Intel Raptor Lake, Windows: 491 prefill, 10.1 decode tok/s, 2,734 MB (conflicts in scale with the Lunar Lake 30 tok/s) — [litert-community card](https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm)

Image encoding on CPU, other models (scale reference only):
- 2.73 s for one 640x400 image (260 tokens), Ryzen 7 9800X3D, 8 threads, model "Swift 1.5 IQ3_XXS" (not a candidate) — [issue 767](https://github.com/Niko1221/Strata/issues/767)
- Qwen3.8-27B BF16 projector, Ryzen 9950X 16 threads: about 338 ms at 448x448, 1.8 s at 896x896, 3.4 s at 1120x1120 (secondary write-up of a PR) — [rohitai](https://rohitai.com/blog/llama-cpp-b11398-x86-tinyblas-k-tail-vision-performance)
- 82 s per image slice in `llama-server` while `llama-cli` was fast, Qwen3.5-9B — [issue 22582](https://github.com/ggml-org/llama.cpp/issues/22582)

### Inferences
- An older laptop is much slower than the 9800X3D/9950X above, likely several times. Image encoding grows steeply with resolution, so it will probably dominate for short coordinate answers.
- The 1024-image-token minimum for Qwen grounding raises CPU encode cost compared with tiny-image captioning figures.
- Projected RAM is above file size (weights + projector + context + encoder buffers). The sub-1B models should fit in an 8 GB laptop; this is an estimate, not a measurement.

### Gaps
- No encode/generate split on stated x86 CPU hardware for any candidate.
- No measured RSS for any llama.cpp run of a candidate.

## CPU instruction requirements

### Takeaway
Official llama.cpp x64 release builds select a CPU variant at run time down to plain x64, so pre-AVX2 machines should work (slowly). Other stacks are less certain.

### Cited Findings
- llama.cpp release workflow builds Linux and Windows x64 CPU with `GGML_NATIVE=OFF`, `GGML_BACKEND_DL=ON`, `GGML_CPU_ALL_VARIANTS=ON` — [release.yml](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/.github/workflows/release.yml)
- Variants include `x64`, `sse42`, `sandybridge` (AVX), `ivybridge` and `piledriver` (non-MSVC only), `haswell` (AVX2+FMA+F16C+BMI2), and AVX-512/AMX ones — [ggml CMakeLists](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/ggml/src/CMakeLists.txt)
- Source builds default to the build machine's CPU (`GGML_NATIVE`) — [build.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/build.md). A binary built on a newer machine can fail with SIGILL on an older one.
- Ollama's server build also uses `GGML_CPU_ALL_VARIANTS` — [Ollama CMakeLists](https://raw.githubusercontent.com/ollama/ollama/main/llama/server/CMakeLists.txt). Its GPU docs state no CPU requirement — [docs](https://docs.ollama.com/gpu). A third-party guide claims the prebuilt runner needs AVX/AVX2 (Windows exit 0xc0000409) — [runaihome](https://runaihome.com/blog/ollama-llama-runner-process-terminated-fix-2026/). Conflict unresolved.
- OpenVINO lists 6th-14th gen Core, Core Ultra, Xeon Scalable, and Atom with SSE4.2 — [system requirements](https://docs.openvino.ai/2026/about-openvino/release-notes-openvino/system-requirements.html)
- PyTorch: whether non-AVX2 support stays was raised in June 2026, no decision seen — [dev-discuss](https://dev-discuss.pytorch.org/t/dropping-avx-support-avx2-only/202); older CPUs have SIGILL reports — [forum](https://discuss.pytorch.org/t/illegal-instruction-core-dumped-when-importing-pytorch/196950)

### Inferences
- On an unknown older laptop, try the official llama.cpp release binary first. Check flags with `lscpu | grep -o 'avx2\|avx\b\|sse4_2' | sort -u` (Linux).
- Pre-6th-gen Intel is outside OpenVINO's listed support.
- `llama-cpp-python` installed from source compiles natively; do it on the target machine.

### Gaps
- No confirmed minimum instruction set for current PyTorch or ONNX Runtime wheels.
- LiteRT-LM CPU instruction requirement: not researched.

## Simplest way to try two or three models in Python

### Takeaway
Use the llama.cpp release binary through `subprocess` for GGUF models (no torch), and it logs image-encode time. Use a separate `transformers` script for Florence-2.

### Cited Findings
- `llama-mtmd-cli` loads local files with `-m` and `--mmproj` (or `-hf` to download) — [multimodal.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/multimodal.md), [Liquid docs](https://docs.liquid.ai/deployment/on-device/llama-cpp.md)
- llama.cpp logs `image slice encoded in N ms` — [issue 22582](https://github.com/ggml-org/llama.cpp/issues/22582)
- `llama-server` offers an OpenAI-compatible API accepting base64 `image_url` — [Liquid docs](https://docs.liquid.ai/deployment/on-device/llama-cpp.md)
- Florence-2 native code — [transformers docs](https://huggingface.co/docs/transformers/main/en/model_doc/florence2)

### Inferences
Untested sketch. Download GGUF and projector once, then run offline. Put the two files for each model in `models/<name>/`, the projector name starting with `mmproj`.

```python
import pathlib, subprocess, sys, time

PROMPT = ('Detect all instances of: hole. Response must be a JSON array: '
          '[{"label": ..., "bbox": [x1, y1, x2, y2]}, ...]. Coordinates are normalized to [0,1].')

for d in sorted(pathlib.Path("models").iterdir()):
    mm = next(d.glob("mmproj*.gguf"))
    model = next(p for p in d.glob("*.gguf") if not p.name.startswith("mmproj"))
    t = time.time()
    r = subprocess.run(["llama-mtmd-cli", "-m", str(model), "--mmproj", str(mm),
                        "--image", sys.argv[1], "-p", PROMPT, "-n", "256",
                        "--temp", "0", "-ngl", "0"],
                       capture_output=True, text=True)
    print(f"== {d.name} rc={r.returncode} wall={time.time()-t:.1f}s (includes model load)")
    print(r.stdout)
    print("\n".join(l for l in r.stderr.splitlines() if "encoded" in l or "eval time" in l))
```

Florence-2 (set `HF_HUB_OFFLINE=1` after first download):

```python
import sys
from PIL import Image
from transformers import AutoProcessor, Florence2ForConditionalGeneration

name = "florence-community/Florence-2-base"
model = Florence2ForConditionalGeneration.from_pretrained(name)
proc = AutoProcessor.from_pretrained(name)
img = Image.open(sys.argv[1]).convert("RGB")
task = "<CAPTION_TO_PHRASE_GROUNDING>"
inputs = proc(text=task + "hole", images=img, return_tensors="pt")
ids = model.generate(**inputs, max_new_tokens=256, num_beams=1)
text = proc.batch_decode(ids, skip_special_tokens=False)[0]
print(proc.post_process_generation(text, task=task, image_size=img.size))
```

- Suggested trio: LFM2.5-VL-450M (small, documented box prompt), a small Qwen3.5 (grounding), Florence-2-base (true detector-style output). Moondream2 `point()` via transformers is a fourth option if centre points are what you need.
- Qwen uses its own coordinate convention (Qwen2.5-VL and later commonly 0-1000 or resized pixels; verify per model), so the prompt and parser need per-model adjustment.
- For repeated images, `llama-server` avoids reloading; check encode time against the CLI because of issue 22582.

### Gaps
- Sketch not executed; flags `-n`, `--temp`, `-ngl` are standard llama.cpp options but were not re-checked against current `llama-mtmd-cli` help.
- No evidence gathered on whether any candidate detects small holes accurately; that needs a test on real images.
