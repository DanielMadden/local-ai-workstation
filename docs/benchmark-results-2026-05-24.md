# Benchmark Results - 2026-05-24

These are first-pass local benchmark results from Ollama on this Mac. Each model was run once against three short prompts:

- `short_reasoning`
- `coding_plan`
- `structured_extraction`

The benchmark measures wall-clock time and Ollama-reported generation speed. These numbers are useful for a first comparison, but they are not final quality scores.

## Results

| Model | Prompt | Time | Tokens/sec |
| --- | --- | ---: | ---: |
| `qwen3-coder:30b` | `structured_extraction` | 1.59s | 116.57 |
| `qwen3-coder:30b` | `coding_plan` | 2.78s | 116.72 |
| `qwen3-coder:30b` | `short_reasoning` | 3.85s | 116.09 |
| `gpt-oss:120b` | `structured_extraction` | 6.24s | 78.40 |
| `gpt-oss:120b` | `coding_plan` | 8.29s | 77.95 |
| `gpt-oss:120b` | `short_reasoning` | 30.34s | 75.84 |
| `glm-4.7-flash:q8_0` | `structured_extraction` | 16.86s | 62.91 |
| `glm-4.7-flash:q8_0` | `short_reasoning` | 17.14s | 61.32 |
| `glm-4.7-flash:q8_0` | `coding_plan` | 19.72s | 61.94 |
| `gemma4:31b-mlx` | `structured_extraction` | 18.46s | 23.29 |
| `gemma4:31b-mlx` | `short_reasoning` | 21.82s | 24.29 |
| `gemma4:31b-mlx` | `coding_plan` | 32.33s | 23.58 |
| `qwen3.5:27b-q8_0` | `coding_plan` | 134.81s | 13.47 |
| `qwen3.5:27b-q8_0` | `structured_extraction` | 146.63s | 13.37 |
| `qwen3.5:27b-q8_0` | `short_reasoning` | 210.68s | 13.78 |

## Early Read

Performance only:

1. `qwen3-coder:30b` is the fastest by a large margin.
2. `gpt-oss:120b` is surprisingly strong for its size.
3. `glm-4.7-flash:q8_0` is mid-pack and may still be useful as a faster general model.
4. `gemma4:31b-mlx` is slower than expected in this Ollama setup.
5. `qwen3.5:27b-q8_0` is currently too slow to justify as a daily driver unless its answer quality is much better.

## Caveats

- Each model was run once, so results include warmup/load effects.
- Prompt lengths were short.
- Quality was not graded yet.
- `qwen3-embedding:latest` was excluded because it is an embedding model, not a chat generation model.

## Recommended Next Benchmark

Run warmed-up repeats:

```sh
python3 scripts/benchmark_ollama.py --repeat 3
```

Then manually review `benchmarks/results*.jsonl` for output quality.
