# PROTOTYPE: can a small VLM point at pellet holes?

Throwaway. Why this model: [research report](../../docs/research/vlm-hole-detection/report.md).

```bash
pip install -r requirements.txt
llama-server -m Qwen3.5-4B-Q4_K_M.gguf --mmproj mmproj-F16.gguf --port 8765 \
  -c 8192 -t 6 --image-min-tokens 1024 --reasoning off --offline
python ask.py truth.json /path/to/precision-examples
```

`truth.json` holds hole positions marked by eye on the example photos (not in this repository). Merged clusters are circled and not scored either way.

## Result, 2026-12-28

Qwen3.5 GGUF (Q4_K_M) in llama.cpp b13751, CPU only, Core Ultra 9 386H, 6 threads. Each photo cut into 2x2 tiles.

| | 4B | 2B |
|---|---|---|
| Separate holes found, 5 paper close-ups | 22 of 22 | 11 of 22 |
| False holes, paper | 5 (all on one card) | 8 |
| Separate holes found, 3 TV shots | 3 of 3 | 1 of 3 |
| False holes, TV | 16 | 6 |
| Median centre error | 0.5 mm | 0.8 mm |
| Seconds per tile | 38 | 24 |

- **4B finds holes on paper with no training.** On the TV it invents many, including runs of evenly spaced points along the ring numbers.
- **2B is not usable** as tried.
- **Too slow as a primary finder:** about 2.5 minutes per picture on a new laptop.
- Centre error is against marks made by eye, so it cannot confirm the 0.5 mm that scoring needs.

Not tried: the model as a checker of one crop proposed by frame differencing, rectified tiles, tiles of a clean card, shot-by-shot recordings, other models.
