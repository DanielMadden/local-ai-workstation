#!/bin/sh
set -eu

RUNTIME_NODE="/opt/homebrew/opt/node@24/bin/node"
OPENCLAW_CLI="$HOME/.openclaw/runtime/node_modules/openclaw/openclaw.mjs"
PROGRAMMING_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)"
SCREEN_AGENT_DIR="$PROGRAMMING_DIR/tools/screen-agent"
SCREEN_AGENT_BIN="$SCREEN_AGENT_DIR/.venv/bin/screen-agent"
EXTENSION_DIR="$SCREEN_AGENT_DIR/extension/chrome-extension"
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
    chrome_app="$(find "$HOME/Library/Caches/ms-playwright" -path '*chrome-mac-arm64/Google Chrome for Testing.app' -print 2>/dev/null | sort | tail -1)"
    if [ -z "$chrome_app" ]; then
      echo "Google Chrome for Testing was not found in the Playwright cache." >&2
      exit 1
    fi
    url="${1:-about:blank}"
    mkdir -p "$AGENT_PROFILE"
    open -na "$chrome_app" --args \
      --user-data-dir="$AGENT_PROFILE" \
      --load-extension="$EXTENSION_DIR" \
      --disable-extensions-except="$EXTENSION_DIR" \
      --remote-debugging-port=9223 \
      --use-mock-keychain \
      "$url"
    ;;
  cli)
    openclaw "$@"
    ;;
  *)
    cat >&2 <<'EOF'
Usage: ./scripts/openclaw.sh [status|dashboard|gateway|bridge|browser|cli] [args]

  status            Check the OpenClaw Gateway and Screen Agent DOM bridge
  dashboard         Open the token-authenticated OpenClaw Control UI
  gateway           Start the installed Gateway service
  bridge            Run the Screen Agent DOM bridge in the foreground
  browser [url]     Launch the isolated Chrome for Testing agent profile
  cli ...           Pass remaining arguments to the pinned OpenClaw CLI
EOF
    exit 2
    ;;
esac
