# Architecture

## Components

```text
Browser
  |
  v
Open WebUI on localhost:3000
  |
  |-- local model calls --> Ollama on host.docker.internal:11434
  |
  `-- web search calls --> SearXNG container on searxng:8080
                            also exposed at localhost:18080
```

## Why This Shape

Ollama is an inference server. It loads model weights and generates text, but it does not decide to open browsers, search the internet, read files, or call APIs by itself.

Open WebUI is the harness. It gives you:

- a browser UI
- model selection
- chat history
- admin settings
- web search integration
- document/RAG features
- tool/function support depending on configuration

SearXNG is the search backend. It queries search providers and exposes JSON results that Open WebUI can inject into the model context.

## What "Internet Access" Means

The local model does not have native internet access. Instead:

1. You ask a question in Open WebUI.
2. Open WebUI decides to use web search when enabled.
3. Open WebUI sends the query to SearXNG.
4. SearXNG returns search results.
5. Open WebUI puts relevant search result text into the model prompt.
6. The model answers using that provided context.

That distinction matters. The model is not independently browsing. The app is retrieving context and giving it to the model.

## What Is Local

Local:

- model inference through Ollama
- Open WebUI database and settings in a Docker volume
- SearXNG container and settings
- chat with local models

Not fully local:

- web search, because SearXNG queries external search engines
- model downloads, because Ollama pulls model files from remote registries
- any optional cloud APIs you may later configure

## Ports

| Port | Service | Notes |
| ---: | --- | --- |
| `3000` | Open WebUI | Main UI |
| `18080` | SearXNG | Search UI and JSON API |
| `11434` | Ollama | Local model API |

Port `8080` was already taken by nginx, so SearXNG is intentionally exposed as `18080`.

## Data Locations

Open WebUI data is stored in this Docker volume:

```text
open-webui-searxng_open-webui-data
```

That name preserves the volume created during the original setup in the Codex scratch directory. Inspect it with:

```sh
docker volume ls | grep open-webui
```

Ollama models are stored by Ollama, normally under:

```text
~/.ollama
```

This repo stores only configuration and documentation, not the downloaded model weights.

## Shared Tool Layer

The next architecture step is a shared local research tool server. It should sit beside Open WebUI and SearXNG rather than inside a single client app.

```text
Codex Desktop / Codex CLI
  |
  |-- direct shell/scripts
  `-- MCP, later
        |
        v
Shared local research tool server on localhost:8765
  |-- OpenAPI for Open WebUI
  |-- manifest for tool discovery
  |-- URL fetch
  |-- YouTube transcript
  |-- Gemini YouTube/video analysis
  `-- Playwright browser automation, later
        ^
        |
Open WebUI container via host.docker.internal:8765
```

See [tool-access-model.md](tool-access-model.md), [tool-registry.md](tool-registry.md), and [web-research-scraping-video-tools.md](web-research-scraping-video-tools.md).
