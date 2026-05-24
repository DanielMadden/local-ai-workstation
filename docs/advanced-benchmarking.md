# Advanced Benchmarking

This repo includes a sampled advanced benchmark harness:

```text
scripts/advanced_benchmark_ollama.py
benchmarks/advanced_tasks.json
```

The goal is practical local model selection, not a formal leaderboard submission. The tasks are inspired by common benchmark families:

- HumanEval/MBPP-style coding tasks with executable unit tests
- SWE-bench-lite-style repository repair tasks with executable tests
- MMLU/GPQA-style multiple-choice reasoning tasks
- strict JSON/schema-following tasks
- RAG/search-answer tasks using local SearXNG retrieval plus Ollama generation

## Run

```sh
python3 scripts/advanced_benchmark_ollama.py \
  --models qwen3-coder:30b gpt-oss:120b \
  --out benchmarks/advanced-results.jsonl \
  --summary benchmarks/advanced-summary.json
```

Dated advanced result files can be committed when they are small enough to review. Promote durable findings into a dated report under `docs/`.

The first run is documented in:

```text
docs/advanced-benchmark-results-2026-05-24.md
```

## Important Limitations

These are benchmark-style tasks, not exact official suites. Official HumanEval, MBPP, SWE-bench, MMLU, and GPQA require their own datasets, harnesses, licensing assumptions, and usually a much larger run budget.

The RAG/search task uses the same local SearXNG service configured for Open WebUI, then sends retrieved snippets to Ollama. It does not currently drive the Open WebUI browser UI or require an Open WebUI API key.

## What Counts As Passing

- Coding tasks: generated Python passes local `unittest` tests.
- Repo tasks: generated JSON maps filenames to complete file contents, files are applied, and tests pass.
- Reasoning tasks: answer letter matches the expected choice.
- JSON tasks: response is raw JSON, required keys exist, and basic schema checks pass.
- RAG/search tasks: answer includes expected terms and source citations like `[1]`.
