# Benchmarking And Optimization

This repo includes a small local benchmark harness for Ollama models.

It measures:

- wall-clock response time
- generated tokens per second when Ollama reports token counts
- prompt evaluation speed when Ollama reports it
- response length
- a short response preview for manual quality checks
- optionally, full responses for local quality review

It does not automatically grade answer quality. Human review still matters, especially for coding and reasoning.

## Quick Benchmark

```sh
cd /Users/danielmadden/Documents/Programming/local-ai-workstation
python3 scripts/benchmark_ollama.py --models qwen3-coder:30b gemma4:31b-mlx --repeat 1
```

Results are written to:

```text
benchmarks/results.jsonl
benchmarks/summary.json
```

Add `--save-responses` when you want to inspect full answers:

```sh
python3 scripts/benchmark_ollama.py \
  --models qwen3-coder:30b gpt-oss:120b \
  --repeat 3 \
  --save-responses \
  --out benchmarks/results-quality.jsonl \
  --summary benchmarks/summary-quality.json
```

Files matching `benchmarks/results*.jsonl` and `benchmarks/summary*.json` are ignored by git. Promote the findings into a Markdown report under `docs/` when they are worth keeping.

## Full Local Benchmark

```sh
python3 scripts/benchmark_ollama.py --repeat 1
```

The default model list excludes `qwen3-embedding:latest` because it is not a chat/generation model.

## Compare One Prompt Across All Chat Models

Edit:

```text
benchmarks/prompts.json
```

Then run:

```sh
python3 scripts/benchmark_ollama.py --repeat 3
```

Use repeated runs because first-token latency and model loading can vary a lot depending on whether a model is already loaded in memory.

## What To Watch

For interactive use:

- wall-clock latency matters most
- tokens per second matters for long answers
- first run can be much slower because the model has to load

For quality:

- check whether the model followed the requested format
- check whether it hallucinated APIs, files, or facts
- check whether code suggestions are testable
- check whether structured JSON is actually valid
- check whether it obeyed length limits and "return only" constraints

## Optimization Knobs

### Choose Smaller Or More Efficient Models

The largest model is not always the best user experience. `gpt-oss:120b` may reason better, but `qwen3-coder:30b` or `gemma4:31b-mlx` may feel much better interactively.

### Keep Context Reasonable

Larger context windows cost memory and time. The benchmark uses:

```text
num_ctx = 4096
```

Increase it only when the task needs more context.

### Lower Temperature For Repeatable Tests

The benchmark uses:

```text
temperature = 0.2
```

Lower values make results more repeatable. Higher values may improve brainstorming but make benchmarking noisier.

### Avoid Running Multiple Huge Models At Once

On a 128 GB unified-memory Mac, you can run large models, but keeping multiple large models resident can still hurt performance. If performance drops, stop idle tools or restart Ollama.

### Use Apple-Friendly Builds When Quality Is Comparable

MLX or Metal-friendly builds can run better on Apple Silicon. That is a performance/runtime advantage, not a guarantee that the model is smarter.

## Interpreting Results

Good benchmark decisions combine:

- speed numbers from this harness
- manual quality review
- your actual task type
- memory pressure on the machine

The right default model can differ by workflow:

- coding: `qwen3-coder:30b`
- hard reasoning: `gpt-oss:120b`
- everyday chat: start with `qwen3-coder:30b`; use `gpt-oss:120b` when quality matters more than latency
- fast drafts: `qwen3-coder:30b`

Current local benchmark report:

```text
docs/benchmark-results-2026-05-24.md
```

Advanced sampled benchmark report:

```text
docs/advanced-benchmark-results-2026-05-24.md
```
