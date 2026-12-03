#!/bin/sh
set -eu

PROJECT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
SCREEN_AGENT_SOURCE="$PROJECT_DIR/../tools/screen-agent"
RUNTIME_SOURCE="$PROJECT_DIR/macos/openclaw-local-runtime.sh"
MODEL_GUIDE_SOURCE="$PROJECT_DIR/macos/openclaw-model-guide-extension"
SOURCE="$PROJECT_DIR/macos/OpenClaw Local.applescript"
APP_NAME="OpenClaw Local.app"
BUNDLE_ID="com.danielmadden.openclaw-local"
SUPPORT_DIR="$HOME/Library/Application Support/OpenClaw Local"
LAUNCHER="$SUPPORT_DIR/launch.sh"
SCREEN_AGENT_RUNTIME="$HOME/.openclaw/runtime/screen-agent"
SCREEN_AGENT_EXTENSION="$HOME/.openclaw/runtime/screen-agent-extension"
MODEL_GUIDE_EXTENSION="$HOME/.openclaw/runtime/openclaw-model-guide-extension"
OPENCLAW_NODE="/opt/homebrew/opt/node@24/bin/node"
OPENCLAW_CLI="$HOME/.openclaw/runtime/node_modules/openclaw/openclaw.mjs"

if [ ! -f "$SCREEN_AGENT_SOURCE/pyproject.toml" ]; then
  echo "Screen Agent source was not found at $SCREEN_AGENT_SOURCE" >&2
  exit 1
fi

mkdir -p \
  "$SUPPORT_DIR" \
  "$HOME/.openclaw/runtime" \
  "$SCREEN_AGENT_EXTENSION" \
  "$MODEL_GUIDE_EXTENSION"
if [ ! -x "$SCREEN_AGENT_RUNTIME/bin/python" ]; then
  /opt/homebrew/bin/python3 -m venv "$SCREEN_AGENT_RUNTIME"
fi
"$SCREEN_AGENT_RUNTIME/bin/pip" install --quiet --upgrade "$SCREEN_AGENT_SOURCE"
/usr/bin/ditto "$SCREEN_AGENT_SOURCE/extension/chrome-extension" "$SCREEN_AGENT_EXTENSION"
/usr/bin/ditto "$MODEL_GUIDE_SOURCE" "$MODEL_GUIDE_EXTENSION"
/usr/bin/install -m 755 "$RUNTIME_SOURCE" "$LAUNCHER"

"$OPENCLAW_NODE" "$OPENCLAW_CLI" models aliases add \
  FAST-Code-Tools ollama/qwen3-coder:30b >/dev/null
"$OPENCLAW_NODE" "$OPENCLAW_CLI" models aliases add \
  BEST-Reasoning-Review ollama/gpt-oss:120b >/dev/null
"$OPENCLAW_NODE" "$OPENCLAW_CLI" models aliases add \
  VISION-Images-Screenshots ollama/qwen2.5vl:latest >/dev/null

"$OPENCLAW_NODE" "$OPENCLAW_CLI" config set \
  plugins.entries.local-action-agent.config.screenAgentDomStatePath \
  "$HOME/.openclaw/screen-agent/dom/latest.json" >/dev/null
"$OPENCLAW_NODE" "$OPENCLAW_CLI" config set \
  plugins.entries.local-action-agent.config.screenAgentDomRegistryPath \
  "$HOME/.openclaw/screen-agent/dom/tabs.json" >/dev/null
"$OPENCLAW_NODE" "$OPENCLAW_CLI" gateway restart >/dev/null

if [ -w /Applications ]; then
  APP_DIR="/Applications"
else
  APP_DIR="$HOME/Applications"
  mkdir -p "$APP_DIR"
fi
APP_PATH="$APP_DIR/$APP_NAME"

temporary_source="$(mktemp -t openclaw-local-applescript).applescript"
cleanup() {
  rm -f -- "$temporary_source"
}
trap cleanup EXIT HUP INT TERM

escaped_launcher="$(printf '%s' "$LAUNCHER" | sed 's/[&|]/\\&/g')"
sed "s|__OPENCLAW_LAUNCHER__|$escaped_launcher|g" "$SOURCE" >"$temporary_source"

if [ -e "$APP_PATH" ]; then
  backup_path="$HOME/.Trash/OpenClaw Local replaced $(date +%Y%m%d-%H%M%S).app"
  mv "$APP_PATH" "$backup_path"
  echo "Moved the previous launcher to $backup_path"
fi

/usr/bin/osacompile -o "$APP_PATH" "$temporary_source"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier $BUNDLE_ID" "$APP_PATH/Contents/Info.plist" 2>/dev/null \
  || /usr/libexec/PlistBuddy -c "Add :CFBundleIdentifier string $BUNDLE_ID" "$APP_PATH/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleName OpenClaw Local" "$APP_PATH/Contents/Info.plist" 2>/dev/null \
  || /usr/libexec/PlistBuddy -c "Add :CFBundleName string OpenClaw Local" "$APP_PATH/Contents/Info.plist"
/usr/bin/touch "$APP_PATH"
/usr/bin/codesign --force --deep --sign - "$APP_PATH"

if [ "${1:-}" != "--no-dock" ] && ! defaults read com.apple.dock persistent-apps 2>/dev/null | grep -q "$BUNDLE_ID"; then
  app_url="file://$(printf '%s/' "$APP_PATH" | sed 's/ /%20/g')"
  dock_entry="<dict><key>tile-data</key><dict><key>bundle-identifier</key><string>$BUNDLE_ID</string><key>file-data</key><dict><key>_CFURLString</key><string>$app_url</string><key>_CFURLStringType</key><integer>15</integer></dict><key>file-label</key><string>OpenClaw Local</string></dict><key>tile-type</key><string>file-tile</string></dict>"
  defaults write com.apple.dock persistent-apps -array-add "$dock_entry"
  killall Dock >/dev/null 2>&1 || true
fi

echo "Installed $APP_PATH"
open "$APP_PATH"
