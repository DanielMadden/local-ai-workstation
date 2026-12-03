# Tool Registry

Last updated: 2026-12-03

This is the human-readable tool map. Keep it aligned with `tool-registry.json`.

## Current Built-In Tools

| Tool | Status | Primary users | Notes |
| --- | --- | --- | --- |
| Shell/filesystem | Enabled in Codex | Codex Desktop, Codex CLI | Full local permissions are configured for this trusted workspace. |
| Web search | Enabled in current Codex chat | Codex Desktop/CLI when available | Use for current or source-sensitive facts. |
| Browser plugin | Enabled in Codex config | Codex Desktop | Best for local web app inspection and screenshots. |
| Chrome plugin | Enabled in Codex config | Codex Desktop | Best for authenticated/user-profile browser work. |
| Computer Use plugin | Enabled in Codex config | Codex Desktop | Best for controlling Mac apps. |
| GitHub plugin | Enabled in Codex config | Codex Desktop | Use for GitHub PR/issues/repo workflows when needed. |
| SearXNG | Enabled | Open WebUI/local models | Private metasearch at `http://localhost:18080`; Open WebUI reaches it as `http://searxng:8080`. |
| Ollama | Enabled | Open WebUI, Codex local-provider mode | Local model server at `http://localhost:11434`. |
| Open WebUI | Enabled | Human + local models | Main local model UI at `http://localhost:3000`. |
| OpenClaw | Enabled | Human + local models | Persistent local-agent Control UI at `http://127.0.0.1:18789`. |
| `local_browser_task` | Enabled | OpenClaw + local models | Policy-bounded browser loop through Local Action Agent and Screen Agent. |

## Planned Shared Research Tools

| Tool | Status | Primary users | Credential | Notes |
| --- | --- | --- | --- | --- |
| `fetch_url` | Planned | Codex, Open WebUI/local models | None initially | Use Jina Reader or local readability extraction. |
| `youtube_transcript` | Runnable, dependency-gated | Codex, Open WebUI/local models | None initially | Use `youtube-transcript-api`; fall back to `yt-dlp`. |
| `youtube_analyze_gemini` | Runnable, key-gated | Codex, Open WebUI/local models | `GEMINI_API_KEY` | Use Gemini for direct public YouTube URL/video understanding. |
| `scrape_url` | Planned | Codex, Open WebUI/local models | Optional provider keys | Use Firecrawl/Tavily/ScrapingBee only when needed. |
| `crawl_site` | Planned | Codex, Open WebUI/local models | Optional provider keys | Use Firecrawl/Tavily/Crawlee. |
| `browser_open_page` | Superseded | Codex, maybe Open WebUI/local models | None | OpenClaw uses `local_browser_task`; a shared OpenAPI browser endpoint remains optional. |
| `browser_snapshot` | Superseded | Codex, maybe Open WebUI/local models | None | Screen Agent provides the observation layer for `local_browser_task`. |

## Shared Tool Server Contract

Default local base URL:

```text
http://localhost:8765
```

Open WebUI Docker URL:

```text
http://host.docker.internal:8765
```

Expected endpoints:

```text
GET  /health
GET  /manifest
GET  /openapi.json
POST /fetch_url
POST /youtube_transcript
POST /youtube_analyze_gemini
```

Runnable script:

```text
scripts/research_tool_server.py
```

Run guide:

```text
docs/research-tool-server.md
```

Future MCP endpoint:

```text
http://localhost:8765/mcp
```

## Access Matrix

| Consumer | Best integration | Notes |
| --- | --- | --- |
| Codex Desktop | shell/script first, MCP later | Already has strong local tooling; shared server prevents one-off scripts from fragmenting. |
| Codex CLI | MCP or shell/script | Best for `codex mcp add`, non-interactive checks, and automation. |
| Open WebUI | OpenAPI | Local models need the harness to call tools for them. |
| OpenClaw | Native plugin | Persistent agent workspace; `local_browser_task` calls the policy runner through stdin. |
| Ollama directly | Not recommended | Ollama is an inference server, not a tool-using agent. |
| Claude Desktop | MCP | Add later if we want Claude to share the same tools. |

## Required Environment Variables

```sh
GEMINI_API_KEY=
FIRECRAWL_API_KEY=
TAVILY_API_KEY=
EXA_API_KEY=
SCRAPINGBEE_API_KEY=
BROWSERBASE_API_KEY=
```

Only `GEMINI_API_KEY` is needed for the first video-analysis implementation. Transcript extraction should work without an API key when captions are available.

## Safety Levels

| Level | Meaning | Examples |
| --- | --- | --- |
| Safe public read | Reads public information only | search, fetch public URL, transcript public video |
| Cloud read | Sends URL/content to third-party API | Gemini, Firecrawl, Tavily, Exa, ScrapingBee |
| Browser read | Opens pages in a controlled browser | Playwright screenshot/snapshot |
| Authenticated read | Uses logged-in sessions | Chrome/profile-dependent browsing |
| Mutating action | Changes external state | posting, buying, deleting, sending, account changes |
| Owner-policy action | Executes only an action/domain explicitly granted in local policy | click, type, select, scroll, navigate, approved submit |

Default policy:

- enable safe public read tools first;
- require API keys for cloud read tools;
- keep authenticated and mutating tools out of the first implementation.
