# Next Tasks

## trackthis: Local Browser-Agentic Capabilities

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

Acceptance criteria:

- Document the viable architecture choices and tradeoffs.
- Identify which option works best for Codex, Claude, and local models.
- Build or configure one minimal local proof of concept.
- Add setup/run instructions and a safety note to this repo.
