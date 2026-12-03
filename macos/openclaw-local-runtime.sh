#!/bin/sh
set -eu

RUNTIME_NODE="/opt/homebrew/opt/node@24/bin/node"
OPENCLAW_CLI="$HOME/.openclaw/runtime/node_modules/openclaw/openclaw.mjs"
SCREEN_AGENT_BIN="$HOME/.openclaw/runtime/screen-agent/bin/screen-agent"
EXTENSION_DIR="$HOME/.openclaw/runtime/screen-agent-extension"
MODEL_GUIDE_EXTENSION_DIR="$HOME/.openclaw/runtime/openclaw-model-guide-extension"
AGENT_PROFILE="$HOME/.openclaw/agent-browser-profile"
SCREEN_STATE_DIR="$HOME/.openclaw/screen-agent"
LOG_DIR="$HOME/.openclaw/logs"

require_file() {
  if [ ! -e "$1" ]; then
    echo "Missing installed OpenClaw component: $1" >&2
    exit 1
  fi
}

openclaw() {
  require_file "$RUNTIME_NODE"
  require_file "$OPENCLAW_CLI"
  "$RUNTIME_NODE" "$OPENCLAW_CLI" "$@"
}

open_browser_url() {
  url="$1"
  if curl --fail --silent --max-time 1 http://127.0.0.1:9223/json/version >/dev/null; then
    printf '%s' "$url" | /usr/bin/python3 -c '
import sys
import urllib.parse
import urllib.request

url = sys.stdin.read()
request = urllib.request.Request(
    "http://127.0.0.1:9223/json/new?" + urllib.parse.quote(url, safe=""),
    method="PUT",
)
with urllib.request.urlopen(request, timeout=5):
    pass
'
    return
  fi

  require_file "$EXTENSION_DIR/manifest.json"
  require_file "$MODEL_GUIDE_EXTENSION_DIR/manifest.json"
  chrome_app="$(find "$HOME/Library/Caches/ms-playwright" -path '*chrome-mac-arm64/Google Chrome for Testing.app' -print 2>/dev/null | sort | tail -1)"
  if [ -z "$chrome_app" ]; then
    echo "Google Chrome for Testing was not found in the Playwright cache." >&2
    exit 1
  fi
  mkdir -p "$AGENT_PROFILE"
  open -na "$chrome_app" --args \
    --user-data-dir="$AGENT_PROFILE" \
    --load-extension="$EXTENSION_DIR,$MODEL_GUIDE_EXTENSION_DIR" \
    --disable-extensions-except="$EXTENSION_DIR,$MODEL_GUIDE_EXTENSION_DIR" \
    --remote-debugging-port=9223 \
    --use-mock-keychain \
    --no-first-run \
    --no-default-browser-check \
    "$url"
}

openclaw gateway start >/dev/null
mkdir -p "$LOG_DIR" "$SCREEN_STATE_DIR/dom"
if ! curl --fail --silent --max-time 2 http://127.0.0.1:8765/health >/dev/null; then
  require_file "$SCREEN_AGENT_BIN"
  SCREEN_AGENT_DOM_STATE_PATH="$SCREEN_STATE_DIR/dom/latest.json" \
  SCREEN_AGENT_DOM_REGISTRY_PATH="$SCREEN_STATE_DIR/dom/tabs.json" \
  SCREEN_AGENT_TRACE_PATH="$SCREEN_STATE_DIR/traces.jsonl" \
    nohup "$SCREEN_AGENT_BIN" bridge serve-dom \
      >"$LOG_DIR/screen-agent-bridge.log" 2>&1 </dev/null &
  bridge_pid=$!
  bridge_ready=false
  for _attempt in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
    if curl --fail --silent --max-time 1 http://127.0.0.1:8765/health >/dev/null; then
      bridge_ready=true
      break
    fi
    if ! kill -0 "$bridge_pid" 2>/dev/null; then
      break
    fi
    sleep 0.25
  done
  if [ "$bridge_ready" != true ]; then
    echo "Screen Agent bridge did not start; see $LOG_DIR/screen-agent-bridge.log" >&2
    exit 1
  fi
fi

dashboard_json="$(openclaw dashboard --yes --no-open --json)"
dashboard_url="$(printf '%s' "$dashboard_json" | /usr/bin/python3 -c 'import json, sys; payload = json.load(sys.stdin); print(payload.get("browserUrl") or payload.get("url") or "")')"
if [ -z "$dashboard_url" ]; then
  echo "OpenClaw did not return a dashboard URL." >&2
  exit 1
fi
open_browser_url "$dashboard_url"
