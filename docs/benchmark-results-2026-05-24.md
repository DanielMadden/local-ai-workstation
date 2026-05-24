# Benchmark Results - 2026-05-24

These are local benchmark results from Ollama on this Mac. The first pass ran every installed chat model once. A warmed follow-up ran the practical candidates three times with full response capture for quality review.

Prompt set:

- `short_reasoning`
- `coding_plan`
- `structured_extraction`

The benchmark measures wall-clock time and Ollama-reported generation speed. Quality was reviewed manually for instruction following, practical usefulness, and strict JSON compliance.

## Warmed Repeat Results

Command:

```sh
python3 scripts/benchmark_ollama.py \
  --models qwen3-coder:30b gpt-oss:120b glm-4.7-flash:q8_0 gemma4:31b-mlx \
  --repeat 3 \
  --save-responses \
  --out benchmarks/results-warmed-2026-05-24.jsonl \
  --summary benchmarks/summary-warmed-2026-05-24.json
```

The raw JSONL/summary files are ignored by git because full model responses can become large and noisy. The durable result is this report.

Median of three warmed runs:

| Model | Prompt | Median time | Median tokens/sec |
| --- | --- | ---: | ---: |
| `qwen3-coder:30b` | `structured_extraction` | 1.04s | 116.28 |
| `qwen3-coder:30b` | `short_reasoning` | 1.07s | 117.50 |
| `qwen3-coder:30b` | `coding_plan` | 2.58s | 115.96 |
| `gpt-oss:120b` | `short_reasoning` | 2.74s | 78.59 |
| `gpt-oss:120b` | `structured_extraction` | 5.94s | 78.17 |
| `gpt-oss:120b` | `coding_plan` | 8.58s | 78.19 |
| `glm-4.7-flash:q8_0` | `short_reasoning` | 12.62s | 62.99 |
| `glm-4.7-flash:q8_0` | `structured_extraction` | 18.32s | 58.33 |
| `glm-4.7-flash:q8_0` | `coding_plan` | 18.49s | 62.01 |
| `gemma4:31b-mlx` | `short_reasoning` | 21.48s | 21.39 |
| `gemma4:31b-mlx` | `structured_extraction` | 22.99s | 21.81 |
| `gemma4:31b-mlx` | `coding_plan` | 34.22s | 21.60 |

Across all nine warmed runs per model:

| Model | Median time | Median tokens/sec | Total time |
| --- | ---: | ---: | ---: |
| `qwen3-coder:30b` | 1.91s | 116.28 | 17.38s |
| `gpt-oss:120b` | 6.17s | 78.30 | 59.27s |
| `glm-4.7-flash:q8_0` | 18.32s | 61.19 | 156.06s |
| `gemma4:31b-mlx` | 23.94s | 21.60 | 240.30s |

## Quality Review

| Model | Quality notes |
| --- | --- |
| `qwen3-coder:30b` | Best overall local daily-driver result. Very fast, concise, followed the coding prompt under 250 words, and returned raw valid JSON in all 3 structured runs. Coding answer was practical, though less deep than `gpt-oss:120b`. |
| `gpt-oss:120b` | Best reasoning/detail quality among tested models. Returned raw valid JSON in all 3 structured runs. Coding answers were strong but exceeded the requested 250-word limit in all warmed runs, so it is less disciplined for tight agent prompts. |
| `glm-4.7-flash:q8_0` | Acceptable short summaries and one decent coding run, but it omitted retry/backoff in 2 of 3 coding runs and wrapped JSON in Markdown fences in all structured runs. It is slower wall-clock than expected for a "flash" candidate in this local setup. |
| `gemma4:31b-mlx` | Good prose and useful coding answers, but slowest among warmed candidates and wrapped JSON in Markdown fences in all structured runs. It is not competitive here unless its writing style is specifically preferred. |

Strict JSON compliance for `structured_extraction`:

| Model | Raw valid JSON |
| --- | ---: |
| `qwen3-coder:30b` | 3 / 3 |
| `gpt-oss:120b` | 3 / 3 |
| `glm-4.7-flash:q8_0` | 0 / 3 |
| `gemma4:31b-mlx` | 0 / 3 |

## Initial Full-Model Pass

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

`qwen3.5:27b-q8_0` was not included in the warmed repeat because the first pass was already too slow for interactive use on this setup.

## Recommendations

Keep:

- `qwen3-coder:30b`: default model for coding, agent-like work, and strict structured output.
- `gpt-oss:120b`: strongest local reasoning model when quality matters more than latency.
- `qwen3-embedding:latest`: keep for embeddings/RAG; it is not part of chat benchmarks.

Remove or deprioritize:

- `qwen3.5:27b-q8_0`: remove unless there is a separate task where it wins quality; the first pass was not usable interactively.
- `gemma4:31b-mlx`: remove unless you specifically want a Gemma-family comparison model. It is slow here and misses strict JSON formatting.
- `glm-4.7-flash:q8_0`: optional short-term keep only if you want to test multilingual behavior. It did not beat `qwen3-coder:30b` or `gpt-oss:120b` on speed/quality in this local setup.

Add candidates to test next:

- A smaller Qwen Coder model, if available in Ollama, for a sub-second coding assistant fallback.
- A current Llama or Mistral-family instruct model around 8B-24B to test everyday chat latency.
- A reranker model if Open WebUI RAG/search quality becomes the bottleneck.

## Caveats

- Prompt set is intentionally small and optimized for workstation triage, not a broad benchmark.
- Results depend on Ollama build, quantization, thermal state, loaded models, and background memory pressure.
- The benchmark does not measure first-token latency separately.
- `qwen3-embedding:latest` was excluded because it is an embedding model, not a chat/generation model.

## Next Benchmark

Use a task-specific benchmark before removing models permanently:

- a repo-local coding task with tests
- a web-search answer through Open WebUI/SearXNG
- a long-document summarization task
- an embeddings/RAG retrieval task with `qwen3-embedding:latest`
