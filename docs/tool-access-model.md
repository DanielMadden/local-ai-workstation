# Tool Access Model

Last updated: 2026-12-03

## Core Answer

You do not need to switch fully to Codex CLI to use these tools.

Use both:

- Codex Desktop: best day-to-day interface for repo work, app plugins, browser/computer-use tools, and long interactive work.
- Codex CLI: best control plane for checking config, adding MCP servers, running non-interactive jobs, and testing tool wiring.
- OpenClaw: persistent local-model agent workspace with chats, projects, worktrees, memory, and native tools.

The shared capability layer should not live inside Codex Desktop or Open WebUI. It should be a separate local tool server that both can call.

## Recommended Shape

```text
Human
  |
  |-- Codex Desktop / Codex CLI
  |     |-- built-in tools: shell, files, web search, browser, computer-use, plugins
  |     |-- external MCP servers from ~/.codex/config.toml
  |     `-- shared local research tool server
  |
  `-- Open WebUI
        |-- local models through Ollama
        |-- SearXNG search
        `-- shared local research tool server through OpenAPI

  `-- OpenClaw
        |-- local models through Ollama
        |-- persistent sessions/workspaces
        `-- local_browser_task through its native plugin

Shared local research tool server
  |-- tool manifest
  |-- fetch URL
  |-- scrape/crawl
  |-- YouTube transcript
  |-- Gemini YouTube/video analysis
  `-- browser automation, later
```

This avoids each app having a different private understanding of what tools exist.

## What Each Entity Can Use

### Codex Desktop

Current local config shows Codex Desktop already has:

- full filesystem/shell permissions for this trusted workspace;
- built-in web search available in this chat environment;
- Browser plugin enabled;
- Chrome plugin enabled;
- Computer Use plugin enabled;
- GitHub plugin enabled;
- MCP support through `~/.codex/config.toml`.

Codex Desktop can use a local research tool server in three ways:

1. Directly through shell commands such as `curl`, `python`, or project scripts.
2. Through an MCP server registered with `codex mcp add`.
3. Through a small repo skill or script that wraps the HTTP API.

Best first path: expose the shared tool server as HTTP/OpenAPI and let Codex call it with local scripts. Add MCP after the server is stable.

### Codex CLI

Codex CLI is installed at:

```text
/Applications/Codex.app/Contents/Resources/codex
```

Useful commands:

```sh
codex mcp list
codex mcp add <name> --url http://localhost:<port>/mcp
codex --search -C /Users/danielmadden/Documents/Programming/local-ai-workstation
codex exec -C /Users/danielmadden/Documents/Programming/local-ai-workstation "check the research tool server health"
```

Use CLI when you want:

- to add or inspect MCP servers;
- repeatable non-interactive runs;
- terminal-visible debugging;
- profile/config experiments;
- automation or scheduled jobs.

You do not need CLI just to benefit from the shared tools once they are exposed.

### Open WebUI and Local Ollama Models

Ollama models cannot use tools by themselves. Open WebUI or another harness must call tools and place results into the model context.

For local models, the first-class integration should be Open WebUI:

- keep SearXNG as normal web search;
- add the shared tool server as an OpenAPI tool server;
- expose only safe, named functions at first:
  - `fetch_url`
  - `youtube_transcript`
  - `youtube_analyze_gemini`
  - `scrape_url`, later
  - `browser_open_page`, later

Open WebUI should see the tool server at:

```text
http://host.docker.internal:<port>
```

because Open WebUI runs in Docker and the tool server runs on the Mac host.

### OpenClaw

OpenClaw is the agent harness for a local model that needs to inspect state,
choose a next action, invoke tools, and retain project/session context. The
native `local_browser_task` plugin delegates browser work to Local Action Agent,
where the owner policy is authoritative, and then to Screen Agent's DOM bridge.

This path is enabled and verified. See [openclaw-workspace.md](openclaw-workspace.md).

### Claude Desktop and Other MCP Clients

These should connect through MCP, not OpenAPI, when possible.

Do not make MCP the first implementation target for this repo. Build the tool server once, then expose adapters:

- OpenAPI for Open WebUI;
- MCP for Codex CLI/Desktop and Claude Desktop;
- simple CLI commands for scripts and debugging.

## Tool Communication Standard

Every shared tool should be documented in three places:

1. `tool-registry.json`: machine-readable truth.
2. `docs/tool-registry.md`: human-readable usage and status.
3. the tool server's `/manifest` or `/openapi.json`: runtime truth.

The registry should answer:

- what the tool does;
- who can use it;
- whether it is enabled now;
- what credentials it needs;
- whether it is local, cloud, or mixed;
- what safety limits apply;
- what command or URL reaches it.

## Setup Phases

### Phase 1: Shared Registry

Create a durable tool registry so every agent has the same map.

Done in this repo:

- `docs/tool-access-model.md`
- `docs/tool-registry.md`
- `tool-registry.json`

### Phase 2: Local Research Tool Server

Build a local server, likely Python FastAPI or Node/Fastify.

Initial endpoints:

```text
GET  /health
GET  /manifest
GET  /openapi.json
POST /fetch_url
POST /youtube_transcript
POST /youtube_analyze_gemini
```

Default port:

```text
8765
```

First runnable script:

```text
scripts/research_tool_server.py
```

Run instructions:

```text
docs/research-tool-server.md
```

### Phase 3: Open WebUI Integration

Add the OpenAPI URL in Open WebUI:

```text
http://host.docker.internal:8765/openapi.json
```

Then test with:

- fetch a normal web page;
- get a YouTube transcript;
- ask Gemini to summarize a public YouTube URL if `GEMINI_API_KEY` is configured.

### Phase 4: Codex Integration

Use direct scripts first:

```sh
curl http://localhost:8765/health
curl http://localhost:8765/manifest
```

Then add MCP if the server exposes it:

```sh
codex mcp add local-research --url http://localhost:8765/mcp
codex mcp list
```

### Phase 5: Browser Automation — Implemented

The local-model browser loop is implemented through OpenClaw, Local Action
Agent, and Screen Agent. Playwright's Chrome for Testing supplies an isolated
browser build/profile for the verified harness; Screen Agent supplies the live
DOM observation/action bridge.

Browser automation should be opt-in and should start with public/non-authenticated pages. Authenticated browsing needs tighter rules because it can act inside real accounts.

## Safety Defaults

- Public research tools can be enabled by default.
- Authenticated account tools should be disabled by default.
- Browser actions should use domain allowlists for recurring jobs.
- Purchasing, posting, deleting, sending email, changing account settings, or managing billing should require explicit human approval.
- API keys should stay in `.env` or the user shell, never committed.

## Decision

Build one shared local research tool server, then connect everything to it.

Codex Desktop remains the main interactive coding environment. Codex CLI becomes the configuration/testing/automation interface. Open WebUI becomes the local-model interface. The registry keeps them aligned.
