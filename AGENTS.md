# Agent Notes

This repo tracks the local AI workstation and the shared tool layer for Codex, Open WebUI, Ollama/local models, and future MCP clients.

Before changing tool integrations, read:

- `docs/tool-access-model.md`
- `docs/tool-registry.md`
- `tool-registry.json`
- `docs/web-research-scraping-video-tools.md`

Keep the human-readable registry and machine-readable registry aligned. If a tool is added, removed, renamed, enabled, or disabled, update both `docs/tool-registry.md` and `tool-registry.json`.

Do not commit real API keys. Use `.env` locally and `.env.example` for placeholders.

Default stance:

- SearXNG remains the default local metasearch layer.
- Open WebUI is the local-model harness.
- Ollama is model inference only, not a tool-using agent by itself.
- Codex Desktop is the main interactive coding environment.
- Codex CLI is the control plane for MCP/config/testing/automation.
- A shared local HTTP/OpenAPI tool server should be the common bridge across all of them.
