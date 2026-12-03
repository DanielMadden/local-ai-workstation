# Local AI Workstation

This repo documents and runs the local AI setup built on this Mac:

- Ollama for local model serving
- Open WebUI for a ChatGPT-style browser interface
- SearXNG for private metasearch
- OpenClaw for persistent local-agent chats, projects, tools, and worktrees
- Local Action Agent plus Screen Agent for policy-bounded browser actions
- Docker Compose to run the web UI and search layer

The important idea is that the model itself does not browse the internet. The surrounding app gives it tools. In this setup, Open WebUI is the app, SearXNG is the web search tool, and Ollama is the local model runtime.

## Quick Start

For normal use, open **OpenClaw Local** from Applications or the Dock. Install
or refresh that Mac app with:

```sh
./scripts/install-openclaw-app.sh
```

The app starts the Gateway and Screen Agent bridge when necessary, then opens
the authenticated Control UI in the isolated agent browser. A built-in **Model
Guide** explains the installed models and annotates the model picker.

For command-line setup or troubleshooting:

```sh
cd /Users/danielmadden/Documents/Programming/local-ai-workstation
docker compose up -d
open http://localhost:3000
```

Open WebUI will ask you to create an account. The first account becomes the admin account.

Useful local URLs:

- Open WebUI: http://localhost:3000
- SearXNG: http://localhost:18080
- Ollama API: http://localhost:11434
- OpenClaw Control UI: http://127.0.0.1:18789

Open the authenticated Control UI with `./scripts/openclaw.sh dashboard`. See
[docs/openclaw-workspace.md](docs/openclaw-workspace.md) for the workspace,
browser-agent architecture, daily commands, and public/private boundary.

## Current Models

These models are installed in Ollama:

| Model | Size | Best use |
| --- | ---: | --- |
| `qwen3-coder:30b` | 18 GB | Coding agent behavior, repo edits, shell/tool workflows |
| `gpt-oss:120b` | 65 GB | General reasoning, hard planning, broad analysis |
| `qwen3-embedding:latest` | 4.7 GB | Embeddings for retrieval/RAG, not normal chat |

See [docs/models.md](docs/models.md) for selection guidance, [docs/benchmarking.md](docs/benchmarking.md) for local performance testing, and [docs/advanced-benchmark-results-2026-05-24.md](docs/advanced-benchmark-results-2026-05-24.md) for sampled coding/reasoning/RAG eval results.

Tool access planning is tracked in [docs/tool-access-model.md](docs/tool-access-model.md), [docs/tool-registry.md](docs/tool-registry.md), and [docs/web-research-scraping-video-tools.md](docs/web-research-scraping-video-tools.md). The first shared research tool server is documented in [docs/research-tool-server.md](docs/research-tool-server.md).

Next tracked work is in [docs/next-tasks.md](docs/next-tasks.md).

## Daily Commands

```sh
# Start the web UI and search service
docker compose up -d

# See service status
docker compose ps

# Follow logs
docker compose logs -f

# Run smoke checks
./scripts/status.sh

# Check the OpenClaw gateway and Screen Agent bridge
./scripts/openclaw.sh status

# Start the complete local agent workspace and open its UI
./scripts/openclaw.sh launch

# Run a small model benchmark
python3 scripts/benchmark_ollama.py --models qwen3-coder:30b gpt-oss:120b --repeat 1

# Stop services
docker compose down
```

Ollama itself runs outside Docker through Homebrew. Check it with:

```sh
brew services list | grep ollama
ollama list
```

## What We Configured

Open WebUI is configured with:

```yaml
OLLAMA_BASE_URL: "http://host.docker.internal:11434"
ENABLE_WEB_SEARCH: "true"
WEB_SEARCH_ENGINE: "searxng"
SEARXNG_QUERY_URL: "http://searxng:8080/search?q=<query>&format=json"
```

`host.docker.internal` lets a Docker container reach a service running directly on the Mac. That is how Open WebUI talks to local Ollama.

SearXNG is mapped to host port `18080` because port `8080` was already used by nginx on this machine.

Open WebUI data is stored in the Docker volume `open-webui-searxng_open-webui-data`, which preserves the data from the original setup location.

## Recommended Starting Workflow

1. Use `qwen3-coder:30b` when you want code help.
2. Use `gpt-oss:120b` when quality matters more than speed.
3. Use `qwen3-coder:30b` as the everyday local chat default unless a task specifically needs `gpt-oss:120b`.
4. Turn on web search in Open WebUI when asking about current events, docs, packages, benchmarks, prices, laws, or anything time-sensitive.
5. Treat local model answers as drafts when stakes are high. Local models are useful, but they are not magically current or infallible.

## Sources

- Open WebUI docs: https://docs.openwebui.com/
- Open WebUI environment configuration: https://docs.openwebui.com/getting-started/env-configuration/
- SearXNG settings: https://docs.searxng.org/admin/settings/settings.html
- SearXNG search API: https://docs.searxng.org/dev/search_api.html
- Ollama docs: https://github.com/ollama/ollama
