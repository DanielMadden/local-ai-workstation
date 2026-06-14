#!/usr/bin/env python3
"""Small local research tool server for Codex and Open WebUI.

No framework dependency is required for the first version. Optional tools are
used when installed/configured:

- youtube-transcript-api for caption transcripts
- yt-dlp as a transcript fallback
- google-genai plus GEMINI_API_KEY for YouTube/video analysis
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


VERSION = "0.1.0"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_BODY_BYTES = 2_000_000


def json_response(handler: BaseHTTPRequestHandler, status: int, payload: dict[str, Any]) -> None:
    body = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Headers", "content-type, authorization")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    handler.end_headers()
    handler.wfile.write(body)


def read_json_body(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    raw_length = handler.headers.get("Content-Length", "0")
    try:
        length = int(raw_length)
    except ValueError as exc:
        raise ValueError("Invalid Content-Length") from exc
    if length > MAX_BODY_BYTES:
        raise ValueError(f"Request body too large; max is {MAX_BODY_BYTES} bytes")
    body = handler.rfile.read(length)
    if not body:
        return {}
    try:
        parsed = json.loads(body.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("JSON body must be an object")
    return parsed


def normalize_url(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("url must be a non-empty string")
    url = value.strip()
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("url must be an absolute http or https URL")
    return url


def fetch_url(payload: dict[str, Any]) -> dict[str, Any]:
    url = normalize_url(payload.get("url"))
    mode = payload.get("mode", "jina")
    if mode != "jina":
        raise ValueError("Only mode='jina' is implemented")

    reader_url = "https://r.jina.ai/" + url
    request = urllib.request.Request(
        reader_url,
        headers={
            "User-Agent": "local-ai-workstation-research-tool-server/0.1",
            "Accept": "text/plain, text/markdown, */*",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            content_type = response.headers.get("Content-Type", "")
            text = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:2000]
        raise RuntimeError(f"Jina Reader HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Jina Reader request failed: {exc}") from exc

    return {
        "ok": True,
        "source_url": url,
        "reader_url": reader_url,
        "content_type": content_type,
        "text": text,
    }


def youtube_video_id(url: str) -> str | None:
    patterns = [
        r"(?:youtube\.com/watch\?v=|youtube\.com/shorts/|youtu\.be/)([A-Za-z0-9_-]{6,})",
        r"youtube\.com/embed/([A-Za-z0-9_-]{6,})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    parsed = urllib.parse.urlparse(url)
    query = urllib.parse.parse_qs(parsed.query)
    if "v" in query and query["v"]:
        return query["v"][0]
    return None


def transcript_with_library(video_id: str, languages: list[str]) -> dict[str, Any]:
    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
    except Exception as exc:
        raise RuntimeError("youtube-transcript-api is not installed") from exc

    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=languages)
    except AttributeError:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id, languages=languages).to_raw_data()

    return {
        "method": "youtube-transcript-api",
        "segments": transcript,
        "text": "\n".join(str(item.get("text", "")) for item in transcript),
    }


def transcript_with_ytdlp(url: str, languages: list[str]) -> dict[str, Any]:
    if not shutil.which("yt-dlp"):
        raise RuntimeError("yt-dlp is not installed or not on PATH")

    lang = languages[0] if languages else "en"
    with tempfile.TemporaryDirectory() as tmpdir:
        output_template = os.path.join(tmpdir, "subtitle.%(ext)s")
        cmd = [
            "yt-dlp",
            "--skip-download",
            "--write-auto-subs",
            "--write-subs",
            "--sub-lang",
            lang,
            "--sub-format",
            "json3/vtt/srv3/best",
            "-o",
            output_template,
            url,
        ]
        completed = subprocess.run(cmd, cwd=tmpdir, capture_output=True, text=True, timeout=90)
        if completed.returncode != 0:
            raise RuntimeError(completed.stderr.strip() or completed.stdout.strip() or "yt-dlp failed")

        subtitle_files = [
            os.path.join(tmpdir, name)
            for name in os.listdir(tmpdir)
            if name.endswith((".json3", ".vtt", ".srv3"))
        ]
        if not subtitle_files:
            raise RuntimeError("yt-dlp did not produce a subtitle file")

        path = subtitle_files[0]
        raw = open(path, "r", encoding="utf-8", errors="replace").read()
        if path.endswith(".json3"):
            parsed = json.loads(raw)
            events = parsed.get("events", [])
            segments = []
            for event in events:
                parts = event.get("segs") or []
                text = "".join(str(part.get("utf8", "")) for part in parts).strip()
                if text:
                    segments.append(
                        {
                            "text": text,
                            "start": event.get("tStartMs", 0) / 1000,
                            "duration": event.get("dDurationMs", 0) / 1000,
                        }
                    )
            return {
                "method": "yt-dlp",
                "segments": segments,
                "text": "\n".join(item["text"] for item in segments),
            }

        return {
            "method": "yt-dlp",
            "segments": [],
            "text": raw,
        }


def youtube_transcript(payload: dict[str, Any]) -> dict[str, Any]:
    url = normalize_url(payload.get("url"))
    languages = payload.get("languages", ["en"])
    if not isinstance(languages, list) or not all(isinstance(item, str) for item in languages):
        raise ValueError("languages must be a list of strings")

    video_id = youtube_video_id(url)
    if not video_id:
        raise ValueError("Could not find a YouTube video id in url")

    errors = []
    try:
        result = transcript_with_library(video_id, languages)
        return {"ok": True, "url": url, "video_id": video_id, **result}
    except Exception as exc:
        errors.append(f"youtube-transcript-api: {exc}")

    try:
        result = transcript_with_ytdlp(url, languages)
        return {"ok": True, "url": url, "video_id": video_id, **result}
    except Exception as exc:
        errors.append(f"yt-dlp: {exc}")

    return {
        "ok": False,
        "url": url,
        "video_id": video_id,
        "errors": errors,
        "message": "Transcript unavailable. Captions may be disabled, blocked, or dependencies may be missing.",
    }


def youtube_analyze_gemini(payload: dict[str, Any]) -> dict[str, Any]:
    url = normalize_url(payload.get("url"))
    prompt = payload.get("prompt", "Summarize this video and list the key points.")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt must be a non-empty string")

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {
            "ok": False,
            "url": url,
            "message": "GEMINI_API_KEY is not configured.",
        }

    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore
    except Exception as exc:
        return {
            "ok": False,
            "url": url,
            "message": "google-genai is not installed. Install with: python3 -m pip install google-genai",
            "error": str(exc),
        }

    model = payload.get("model", "gemini-2.5-flash")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("model must be a non-empty string")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=types.Content(
            parts=[
                types.Part(file_data=types.FileData(file_uri=url)),
                types.Part(text=prompt),
            ]
        ),
    )
    return {
        "ok": True,
        "url": url,
        "model": model,
        "text": getattr(response, "text", ""),
    }


def manifest() -> dict[str, Any]:
    return {
        "name": "local-ai-workstation-research-tools",
        "version": VERSION,
        "base_url": f"http://localhost:{DEFAULT_PORT}",
        "tools": [
            {
                "name": "fetch_url",
                "method": "POST",
                "path": "/fetch_url",
                "status": "enabled",
                "credentials": [],
            },
            {
                "name": "youtube_transcript",
                "method": "POST",
                "path": "/youtube_transcript",
                "status": "enabled_if_dependencies_available",
                "credentials": [],
            },
            {
                "name": "youtube_analyze_gemini",
                "method": "POST",
                "path": "/youtube_analyze_gemini",
                "status": "enabled_if_gemini_key_and_package_available",
                "credentials": ["GEMINI_API_KEY"],
            },
        ],
    }


def openapi_schema() -> dict[str, Any]:
    request_url_schema = {
        "type": "object",
        "required": ["url"],
        "properties": {
            "url": {"type": "string", "description": "Absolute http or https URL."}
        },
    }
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Local AI Workstation Research Tools",
            "version": VERSION,
        },
        "servers": [
            {"url": f"http://localhost:{DEFAULT_PORT}"},
            {"url": f"http://host.docker.internal:{DEFAULT_PORT}"},
        ],
        "paths": {
            "/health": {
                "get": {
                    "operationId": "health",
                    "summary": "Check tool server health",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/manifest": {
                "get": {
                    "operationId": "manifest",
                    "summary": "List available research tools",
                    "responses": {"200": {"description": "Tool manifest"}},
                }
            },
            "/fetch_url": {
                "post": {
                    "operationId": "fetch_url",
                    "summary": "Fetch a public URL as LLM-friendly text through Jina Reader",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": request_url_schema}},
                    },
                    "responses": {"200": {"description": "Fetched text"}},
                }
            },
            "/youtube_transcript": {
                "post": {
                    "operationId": "youtube_transcript",
                    "summary": "Return transcript text for a public YouTube video when captions are available",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["url"],
                                    "properties": {
                                        "url": {"type": "string"},
                                        "languages": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                            "default": ["en"],
                                        },
                                    },
                                }
                            }
                        },
                    },
                    "responses": {"200": {"description": "Transcript result"}},
                }
            },
            "/youtube_analyze_gemini": {
                "post": {
                    "operationId": "youtube_analyze_gemini",
                    "summary": "Ask Gemini to analyze a public YouTube URL",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["url"],
                                    "properties": {
                                        "url": {"type": "string"},
                                        "prompt": {"type": "string"},
                                        "model": {"type": "string", "default": "gemini-2.5-flash"},
                                    },
                                }
                            }
                        },
                    },
                    "responses": {"200": {"description": "Gemini analysis result"}},
                }
            },
        },
    }


class ResearchToolHandler(BaseHTTPRequestHandler):
    server_version = f"ResearchToolServer/{VERSION}"

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("%s - - [%s] %s\n" % (self.address_string(), self.log_date_time_string(), fmt % args))

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "content-type, authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        if path == "/health":
            json_response(self, 200, {"ok": True, "version": VERSION})
        elif path == "/manifest":
            json_response(self, 200, manifest())
        elif path == "/openapi.json":
            json_response(self, 200, openapi_schema())
        else:
            json_response(self, 404, {"ok": False, "error": f"Unknown path: {path}"})

    def do_POST(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        try:
            payload = read_json_body(self)
            if path == "/fetch_url":
                result = fetch_url(payload)
            elif path == "/youtube_transcript":
                result = youtube_transcript(payload)
            elif path == "/youtube_analyze_gemini":
                result = youtube_analyze_gemini(payload)
            else:
                json_response(self, 404, {"ok": False, "error": f"Unknown path: {path}"})
                return
            status = 200 if result.get("ok", True) else 424
            json_response(self, status, result)
        except ValueError as exc:
            json_response(self, 400, {"ok": False, "error": str(exc)})
        except Exception as exc:
            json_response(self, 500, {"ok": False, "error": str(exc)})


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the local research tool server.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), ResearchToolHandler)
    print(f"Research tool server listening on http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping research tool server.", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
