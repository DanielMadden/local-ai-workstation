#!/bin/sh
set -eu

RUNTIME_NODE="/opt/homebrew/opt/node@24/bin/node"
OPENCLAW_CLI="$HOME/.openclaw/runtime/node_modules/openclaw/openclaw.mjs"
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SCRIPT_PATH="$SCRIPT_DIR/$(basename -- "$0")"
PROGRAMMING_DIR="$(CDPATH= cd -- "$SCRIPT_DIR/../.." && pwd)"
SCREEN_AGENT_DIR="$PROGRAMMING_DIR/tools/screen-agent"
SCREEN_AGENT_BIN="$SCREEN_AGENT_DIR/.venv/bin/screen-agent"
EXTENSION_DIR="$SCREEN_AGENT_DIR/extension/chrome-extension"
MODEL_GUIDE_EXTENSION_DIR="$SCRIPT_DIR/../macos/openclaw-model-guide-extension"
AGENT_PROFILE="$HOME/.openclaw/agent-browser-profile"

require_file() {
  if [ ! -e "$1" ]; then
    echo "Missing required path: $1" >&2
    exit 1
  fi
}

openclaw() {
  require_file "$RUNTIME_NODE"
  require_file "$OPENCLAW_CLI"
  "$RUNTIME_NODE" "$OPENCLAW_CLI" "$@"
}

command="${1:-status}"
if [ "$#" -gt 0 ]; then
  shift
fi

case "$command" in
  status)
    openclaw gateway status
    printf '\nScreen Agent DOM bridge: '
    if curl --fail --silent --max-time 2 http://127.0.0.1:8765/health >/dev/null; then
      echo "healthy on http://127.0.0.1:8765"
    else
      echo "not responding"
      exit 1
    fi
    ;;
  dashboard)
    openclaw dashboard --yes "$@"
    ;;
  launch)
    openclaw gateway start >/dev/null
    log_dir="$HOME/.openclaw/logs"
    mkdir -p "$log_dir"
    if ! curl --fail --silent --max-time 2 http://127.0.0.1:8765/health >/dev/null; then
      nohup "$SCRIPT_PATH" bridge >"$log_dir/screen-agent-bridge.log" 2>&1 </dev/null &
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
        echo "Screen Agent bridge did not start; see $log_dir/screen-agent-bridge.log" >&2
        exit 1
      fi
    fi
    dashboard_json="$(openclaw dashboard --yes --no-open --json)"
    dashboard_url="$(printf '%s' "$dashboard_json" | /usr/bin/python3 -c 'import json, sys; payload = json.load(sys.stdin); print(payload.get("browserUrl") or payload.get("url") or "")')"
    if [ -z "$dashboard_url" ]; then
      echo "OpenClaw did not return a dashboard URL." >&2
      exit 1
    fi
    "$SCRIPT_PATH" browser "$dashboard_url"
    ;;
  gateway)
    openclaw gateway start "$@"
    ;;
  bridge)
    require_file "$SCREEN_AGENT_BIN"
    cd "$SCREEN_AGENT_DIR"
    exec "$SCREEN_AGENT_BIN" bridge serve-dom "$@"
    ;;
  browser)
    require_file "$EXTENSION_DIR/manifest.json"
    require_file "$MODEL_GUIDE_EXTENSION_DIR/manifest.json"
    url="${1:-about:blank}"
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
      exit 0
    fi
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
    ;;
  cli)
    openclaw "$@"
    ;;
  *)
    cat >&2 <<'EOF'
Usage: ./scripts/openclaw.sh [status|launch|dashboard|gateway|bridge|browser|cli] [args]

  status            Check the OpenClaw Gateway and Screen Agent DOM bridge
  launch            Start everything and open the UI in the isolated browser
  dashboard         Open the token-authenticated OpenClaw Control UI
  gateway           Start the installed Gateway service
  bridge            Run the Screen Agent DOM bridge in the foreground
  browser [url]     Launch the isolated Chrome for Testing agent profile
  cli ...           Pass remaining arguments to the pinned OpenClaw CLI
EOF
    exit 2
    ;;
esac
