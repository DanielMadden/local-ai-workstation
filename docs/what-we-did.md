# What We Did

## 1. Installed And Verified Ollama

Ollama is the local model runtime. It exposes an HTTP API on:

```text
http://localhost:11434
```

The local model list currently includes:

```text
gpt-oss:120b
glm-4.7-flash:q8_0
qwen3.5:27b-q8_0
gemma4:31b-mlx
qwen3-embedding:latest
qwen3-coder:30b
```

## 2. Picked Models For Different Jobs

The main split is:

- Qwen Coder for coding-agent style work
- gpt-oss 120B for stronger general reasoning
- Gemma/Qwen/GLM as optional comparison models, not current defaults
- Qwen embedding for retrieval, not chat

## 3. Added A Web Tool Layer

The local models cannot browse by themselves. We added:

- Open WebUI as the chat and tool harness
- SearXNG as the search engine
- Docker Compose as the service runner

Open WebUI is configured to call SearXNG's JSON search endpoint.

## 4. Verified The Setup

Verified:

- Open WebUI returns HTTP 200 at `http://localhost:3000`
- SearXNG returns JSON search results at `http://localhost:18080/search?q=OpenAI&format=json`
- Open WebUI's container can reach Ollama at `host.docker.internal:11434`
- Open WebUI's container can reach SearXNG at `searxng:8080`

## 5. Turned It Into This Repo

This repo now contains the reusable configuration and notes:

```text
docker-compose.yml
searxng/settings.yml
scripts/status.sh
docs/
```

The repo does not contain model weights. Those remain managed by Ollama.

## 6. Benchmarked Local Models

The warmed repeat benchmark found:

- `qwen3-coder:30b` is the best daily default on this machine.
- `gpt-oss:120b` is the best high-quality local reasoning model.
- `gemma4:31b-mlx`, `qwen3.5:27b-q8_0`, and `glm-4.7-flash:q8_0` are optional or removable unless a specific future benchmark shows a workload where they win.

See:

```text
docs/benchmark-results-2026-05-24.md
```
