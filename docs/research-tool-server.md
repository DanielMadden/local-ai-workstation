# Research Tool Server

This is the first shared tool server for Codex, Open WebUI/local models, and future MCP clients.

Script:

```text
scripts/research_tool_server.py
```

## Run

One-time local dependency setup:

```sh
cd /Users/danielmadden/Documents/Programming/local-ai-workstation
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-research-tools.txt
```

Run the server:

```sh
cd /Users/danielmadden/Documents/Programming/local-ai-workstation
. .venv/bin/activate
python scripts/research_tool_server.py --host 127.0.0.1 --port 8765
```

Health check:

```sh
curl http://localhost:8765/health
```

Manifest:

```sh
curl http://localhost:8765/manifest
```

OpenAPI schema:

```sh
curl http://localhost:8765/openapi.json
```

Open WebUI should use this URL:

```text
http://host.docker.internal:8765/openapi.json
```

## Endpoints

### `POST /fetch_url`

Fetches a public URL as LLM-friendly markdown/text through Jina Reader.

```sh
curl -s http://localhost:8765/fetch_url \
  -H 'content-type: application/json' \
  -d '{"url":"https://example.com"}'
```

### `POST /youtube_transcript`

Returns captions/transcript for a public YouTube video when captions are available.

```sh
curl -s http://localhost:8765/youtube_transcript \
  -H 'content-type: application/json' \
  -d '{"url":"https://www.youtube.com/watch?v=VIDEO_ID","languages":["en"]}'
```

Optional dependencies:

```sh
brew install yt-dlp
```

The Python dependency setup above installs `youtube-transcript-api`. The server tries that first and falls back to `yt-dlp` if `yt-dlp` is installed.

### `POST /youtube_analyze_gemini`

Asks Gemini to analyze a public YouTube URL directly.

```sh
export GEMINI_API_KEY='...'

curl -s http://localhost:8765/youtube_analyze_gemini \
  -H 'content-type: application/json' \
  -d '{"url":"https://www.youtube.com/watch?v=VIDEO_ID","prompt":"Summarize this video."}'
```

This sends the YouTube URL and prompt to Gemini. Use transcript extraction when exact wording matters.

## Codex Usage

Codex Desktop can call the server through shell commands or small scripts.

Codex CLI can also use it directly:

```sh
codex exec -C /Users/danielmadden/Documents/Programming/local-ai-workstation "check http://localhost:8765/health"
```

If an MCP adapter is added later:

```sh
codex mcp add local-research --url http://localhost:8765/mcp
codex mcp list
```

## Local Model Usage

Local Ollama models do not call this server directly. Open WebUI should call it as an OpenAPI tool, then pass the returned text into the model context.

Use:

```text
http://host.docker.internal:8765/openapi.json
```

inside Open WebUI.
