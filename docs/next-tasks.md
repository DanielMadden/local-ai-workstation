# Next Tasks

## Completed: Local Browser-Agentic Capabilities

Goal: figure out how to enable browser-agentic capabilities locally, meaning an interaction/read/feedback loop where an agent can inspect a browser page, click/type/navigate, observe the result, and continue.

Target consumers:

- Codex
- Claude
- local Ollama/Open WebUI models

Questions to answer:

- What browser-control options are available locally on this Mac?
- Can Codex expose or reuse browser automation against local web apps and arbitrary URLs?
- Can Claude Desktop use a browser automation MCP server locally?
- Can Open WebUI or local Ollama models call browser automation tools, or do they need an external agent harness?
- What is the safest local architecture for browser actions, credentials, and filesystem/network boundaries?
- What minimal proof of concept should be built first?

Likely investigation paths:

- Playwright-based local browser controller
- MCP browser/computer-use servers for Claude Desktop or other MCP clients
- Open WebUI tool/function calling support
- A small local agent service that couples Ollama generation with browser observations/actions
- Existing projects such as browser-use, Stagehand, Playwright MCP, or similar browser-agent frameworks
- Web research/scraping/video tool lanes documented in [web-research-scraping-video-tools.md](web-research-scraping-video-tools.md)

Acceptance criteria:

- Document the viable architecture choices and tradeoffs.
- Identify which option works best for Codex, Claude, and local models.
- Build or configure one minimal local proof of concept.
- Add setup/run instructions and a safety note to this repo.

Completed on 2026-12-03 with OpenClaw, Local Action Agent, Screen Agent, Ollama,
and an isolated Chrome for Testing profile. See
[openclaw-workspace.md](openclaw-workspace.md),
[architecture.md](architecture.md), and [tool-registry.md](tool-registry.md).
The live proof used the real local model and independently verified resulting
browser state.

## trackthis: YouTube and Website Research Tool Server

Goal: add a small local tool server that Open WebUI can call for richer research than SearXNG alone.

Reference research:

- [tool-access-model.md](tool-access-model.md)
- [tool-registry.md](tool-registry.md)
- [research-tool-server.md](research-tool-server.md)
- [web-research-scraping-video-tools.md](web-research-scraping-video-tools.md)

Initial endpoints:

- `GET /health`
- `POST /fetch_url`
- `POST /youtube_transcript`
- `POST /youtube_analyze_gemini`

Default implementation choices:

- Use Jina Reader or local readability extraction for simple URL fetches.
- Use `youtube-transcript-api` first for transcripts, with `yt-dlp` as a fallback.
- Use Gemini API for direct public YouTube URL video understanding.
- Expose the server through OpenAPI first, because Open WebUI currently recommends OpenAPI for most external tool-server deployments.

Acceptance criteria:

- The tool server runs locally and is reachable from the Open WebUI container through `host.docker.internal`.
- A public web page can be fetched into clean text/markdown.
- A public YouTube video with captions can return a timestamped transcript.
- A public YouTube URL can be summarized through Gemini when `GEMINI_API_KEY` is configured.
- Failure modes are explicit when captions are missing, a video is private/unlisted, or a provider API key is absent.
