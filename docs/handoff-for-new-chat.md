# Local AI Workstation Handoff

Date: 2026-05-24

## Goal

Continue work on the local AI workstation without re-discovering context.

The user wants:

- local Ollama models
- Open WebUI as a local chat/tool harness
- SearXNG web search integration
- documentation in a repo
- local benchmarks for response time, throughput, and model usefulness
- less permission friction in a new chat with full permissions

## Repo

Repo path:

```text
/Users/danielmadden/Documents/Programming/local-ai-workstation
```

Initial commit already made:

```text
b0a470e Document local AI workstation setup
```

Important files:

```text
README.md
docker-compose.yml
docs/architecture.md
docs/models.md
docs/operations.md
docs/what-we-did.md
docs/benchmarking.md
scripts/status.sh
scripts/benchmark_ollama.py
benchmarks/prompts.json
searxng/settings.yml
```

## Services

Open WebUI:

```text
http://localhost:3000
```

SearXNG:

```text
http://localhost:18080
```

Ollama API:

```text
http://localhost:11434
```

Compose command:

```sh
cd /Users/danielmadden/Documents/Programming/local-ai-workstation
docker compose up -d
```

Smoke test:

```sh
./scripts/status.sh
```

## Installed Ollama Models

```text
gpt-oss:120b              65 GB
glm-4.7-flash:q8_0        31 GB
qwen3.5:27b-q8_0          29 GB
gemma4:31b-mlx            20 GB
qwen3-embedding:latest    4.7 GB
qwen3-coder:30b           18 GB
```

Current guidance:

- `qwen3-coder:30b`: coding-agent default
- `gpt-oss:120b`: strongest local general reasoning
- `qwen3-embedding:latest`: embeddings/RAG/memory, not chat
- `glm-4.7-flash:q8_0`: optional multilingual/lightweight comparison model
- `gemma4:31b-mlx`: optional Gemma-family comparison model
- `qwen3.5:27b-q8_0`: remove/deprioritize; first-pass latency was not interactive

## Benchmark Harness

Benchmark runner:

```text
/Users/danielmadden/Documents/Programming/local-ai-workstation/scripts/benchmark_ollama.py
```

Prompt set:

```text
/Users/danielmadden/Documents/Programming/local-ai-workstation/benchmarks/prompts.json
```

Docs:

```text
/Users/danielmadden/Documents/Programming/local-ai-workstation/docs/benchmarking.md
```

Quick benchmark:

```sh
python3 scripts/benchmark_ollama.py --models qwen3-coder:30b gemma4:31b-mlx --repeat 1
```

First benchmark results already observed:

```text
gemma4:31b-mlx coding_plan: 32.33s, 23.58 tok/s
gemma4:31b-mlx short_reasoning: 21.82s, 24.29 tok/s
gemma4:31b-mlx structured_extraction: 18.46s, 23.29 tok/s
qwen3-coder:30b coding_plan: 2.78s, 116.72 tok/s
qwen3-coder:30b short_reasoning: 3.85s, 116.09 tok/s
qwen3-coder:30b structured_extraction: 1.59s, 116.57 tok/s
```

Interpretation so far:

- `qwen3-coder:30b` is dramatically faster than `gemma4:31b-mlx` on the small prompt set.
- Warmed repeat quality review also favored `qwen3-coder:30b` and `gpt-oss:120b`.
- `glm-4.7-flash:q8_0` and `gemma4:31b-mlx` missed strict JSON-only output by wrapping JSON in Markdown fences.
- First run numbers can include model load/warmup effects; use warmed repeats for retention decisions.

## Benchmark Results

The remaining benchmark completed. Report:

```text
docs/benchmark-results-2026-05-24.md
```

Observed results:

```text
qwen3-coder:30b structured_extraction: 1.59s, 116.57 tok/s
qwen3-coder:30b coding_plan: 2.78s, 116.72 tok/s
qwen3-coder:30b short_reasoning: 3.85s, 116.09 tok/s

gpt-oss:120b structured_extraction: 6.24s, 78.40 tok/s
gpt-oss:120b coding_plan: 8.29s, 77.95 tok/s
gpt-oss:120b short_reasoning: 30.34s, 75.84 tok/s

glm-4.7-flash:q8_0 structured_extraction: 16.86s, 62.91 tok/s
glm-4.7-flash:q8_0 short_reasoning: 17.14s, 61.32 tok/s
glm-4.7-flash:q8_0 coding_plan: 19.72s, 61.94 tok/s

gemma4:31b-mlx structured_extraction: 18.46s, 23.29 tok/s
gemma4:31b-mlx short_reasoning: 21.82s, 24.29 tok/s
gemma4:31b-mlx coding_plan: 32.33s, 23.58 tok/s

qwen3.5:27b-q8_0 coding_plan: 134.81s, 13.47 tok/s
qwen3.5:27b-q8_0 structured_extraction: 146.63s, 13.37 tok/s
qwen3.5:27b-q8_0 short_reasoning: 210.68s, 13.78 tok/s
```

## Permission Issue

The current chat lost full permissions and switched to a restricted sandbox. That is why commands started requiring approvals again.

For a new chat, start it with full filesystem/network permissions if available. Then continue from the repo path above.

## Latest Update

Warmed repeat benchmarks were reviewed and summarized in:

```text
docs/benchmark-results-2026-05-24.md
```

Advanced sampled coding/reasoning/schema/RAG benchmarks were added and summarized in:

```text
docs/advanced-benchmark-results-2026-05-24.md
```

The benchmark harness now supports:

```sh
python3 scripts/benchmark_ollama.py --save-responses
```

Use that flag for local quality review; raw `benchmarks/results*.jsonl` and `benchmarks/summary*.json` files remain git-ignored.

Current recommendation:

- Keep `qwen3-coder:30b` as the default local model.
- Keep `gpt-oss:120b` for high-quality local reasoning.
- Keep `qwen3-embedding:latest` for RAG/semantic search.
- Remove or deprioritize `qwen3.5:27b-q8_0`; first-pass latency was not interactive.
- Remove or deprioritize `gemma4:31b-mlx`; warmed repeat was slow and missed strict JSON-only output.
- Treat `glm-4.7-flash:q8_0` as optional; keep only for multilingual/lightweight comparison testing.

Advanced benchmark result:

- `gpt-oss:120b`: 8/8, about 39.33s total.
- `qwen3-coder:30b`: 7/8, about 9.41s total.
- `qwen3-coder:30b` only missed a whitespace-only input edge case in one HumanEval/MBPP-style coding task.

## Suggested Next Steps

1. Decide whether to actually remove deprioritized models with `ollama rm`.
2. Benchmark a smaller Qwen Coder model as a faster fallback.
3. Run a task-specific web-search benchmark through Open WebUI/SearXNG.
4. Benchmark memory/RAG behavior separately with `qwen3-embedding:latest`.
