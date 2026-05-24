# Advanced Benchmark Results - 2026-05-24

This run used the sampled advanced benchmark harness:

```sh
python3 scripts/advanced_benchmark_ollama.py \
  --models qwen3-coder:30b gpt-oss:120b \
  --out benchmarks/advanced-results-2026-05-24.jsonl \
  --summary benchmarks/advanced-summary-2026-05-24.json
```

The suite is benchmark-style, not an official leaderboard run. It includes:

- 2 HumanEval/MBPP-style coding tasks with executable unit tests
- 1 SWE-bench-lite-style repository repair task with executable tests
- 2 MMLU/GPQA-style multiple-choice reasoning tasks
- 1 strict JSON/schema-following task
- 2 RAG/search-answer tasks using local SearXNG retrieval plus Ollama generation

## Summary

| Model | Passed | Total | Total elapsed |
| --- | ---: | ---: | ---: |
| `gpt-oss:120b` | 8 | 8 | 39.33s |
| `qwen3-coder:30b` | 7 | 8 | 9.41s |

## Category Results

| Model | Category | Passed | Total | Elapsed |
| --- | --- | ---: | ---: | ---: |
| `gpt-oss:120b` | coding | 2 | 2 | 14.47s |
| `gpt-oss:120b` | repo tasks | 1 | 1 | 7.03s |
| `gpt-oss:120b` | reasoning | 2 | 2 | 5.07s |
| `gpt-oss:120b` | JSON schema | 1 | 1 | 4.22s |
| `gpt-oss:120b` | RAG/search | 2 | 2 | 8.54s |
| `qwen3-coder:30b` | coding | 1 | 2 | 3.83s |
| `qwen3-coder:30b` | repo tasks | 1 | 1 | 1.44s |
| `qwen3-coder:30b` | reasoning | 2 | 2 | 0.46s |
| `qwen3-coder:30b` | JSON schema | 1 | 1 | 1.29s |
| `qwen3-coder:30b` | RAG/search | 2 | 2 | 2.40s |

## Failure Review

`qwen3-coder:30b` failed `humaneval_style_parse_ranges`.

The task specified that empty input returns an empty list. The generated implementation handled `""` but not whitespace-only input like `"   "`. The unit test expected `parse_ranges("   ") == []`, but the model stripped each split item and raised `ValueError` for the empty item.

This is a useful edge-case signal: `qwen3-coder:30b` is very fast and usually practical, but it can miss small boundary conditions unless prompted to reason through tests or edge cases.

## Interpretation

`gpt-oss:120b` is the stronger model on this sampled advanced suite. It passed every task, including both executable coding tasks and the repository repair task.

`qwen3-coder:30b` remains the best interactive default. It completed the suite about 4x faster than `gpt-oss:120b` and passed 7 of 8 tasks. Its only miss was a narrow edge case in a HumanEval-style function.

For actual use:

- Use `qwen3-coder:30b` for fast iteration, repo navigation, and most local coding.
- Use `gpt-oss:120b` for hard code generation, careful review, and tasks where edge-case correctness matters more than latency.
- Keep using `qwen3-embedding:latest` for future RAG/semantic-search benchmarks; it was not part of this generation suite.

## Limitations

- This is a tiny sampled suite, not official HumanEval, MBPP, SWE-bench-lite, MMLU, or GPQA.
- The RAG/search path uses local SearXNG retrieval and Ollama generation. It exercises the same SearXNG service configured for Open WebUI, but it does not drive the Open WebUI UI or authenticated API.
- The test count is intentionally small to make local iteration cheap. Add more tasks before making irreversible model-removal decisions based only on this suite.
