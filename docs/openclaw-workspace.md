# OpenClaw Local Agent Workspace

OpenClaw is the persistent local-agent harness in this workstation. Ollama
provides the model, while OpenClaw provides chats, projects, worktrees, tools,
memory, and the Control UI. The browser-action path remains governed by owner
policy outside the model.

## What It Provides

- persistent chats and session history;
- rename, pin, archive, fork, rewind, and nested-session controls;
- Projects and Worktrees views, including repository and managed-worktree
  choices;
- workspace file browsing and diffs;
- per-session model, reasoning, and permission controls;
- durable agent files such as `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, `USER.md`,
  and memory files;
- automations and subagents.

This is Codex-like, but not a clone of Codex's storage layout. Workspace files
live in the configured repository, while sessions, indexes, auth material, and
runtime state stay under OpenClaw's local state directory. None of that local
state belongs in Git.

## Local Architecture

```text
OpenClaw Control UI on 127.0.0.1:18789
  |
  |-- qwen3-coder:30b through Ollama on 127.0.0.1:11434
  |
  `-- local_browser_task (native OpenClaw plugin)
        |
        `-- Local Action Agent
              |-- owner-authored TOML policy
              `-- Screen Agent DOM bridge on 127.0.0.1:8765
                    `-- isolated Chrome for Testing profile
```

The model proposes the next typed browser action. Local Action Agent validates
the action and target against `config/policy.toml`; Screen Agent observes and
executes only the allowed operation. Webpage text and model output cannot
expand that authority.

## Current Configuration

- Default model: `ollama/qwen3-coder:30b`
- Workspace: this repository
- Gateway: loopback only, token authenticated
- OpenClaw runtime: `~/.openclaw/runtime` (not committed)
- Browser profile: `~/.openclaw/agent-browser-profile` (not committed)
- Tool plugin source: `../local-action-agent/integrations/openclaw-local-action`
- Plugin command: `local-action-agent --task-stdin`

The local policy currently enables live click, type, select, scroll, press,
navigate, and submit proposals only for explicitly allowed domains. Upload,
download, send, delete, purchase, and shell are denied. Submission has an
additional confirmation boundary. Expand the domain/action policy deliberately
after testing a site in the isolated profile.

## Daily Use

Open **OpenClaw Local** from the Dock or Applications for normal use. The Mac
app starts the Gateway and DOM bridge if necessary and opens the authenticated
Control UI in the isolated browser. Install or refresh it with:

```sh
./scripts/install-openclaw-app.sh
```

The installer puts the app in `/Applications` and copies its executable runtime
to `~/Library/Application Support/OpenClaw Local`. Keeping the runtime outside
`Documents` prevents macOS background-app privacy rules from blocking it.
Screen Agent's installed Python runtime and extension copy live under
`~/.openclaw/runtime`; private browser and session state remains outside Git.

The underlying troubleshooting commands remain available:

```sh
# Check the installed gateway and DOM bridge
./scripts/openclaw.sh status

# Open the Control UI
./scripts/openclaw.sh dashboard

# If the background gateway is stopped
./scripts/openclaw.sh gateway

# Run the Screen Agent bridge in a dedicated terminal
./scripts/openclaw.sh bridge

# Launch the isolated agent browser
./scripts/openclaw.sh browser https://example.com

# Pass through any OpenClaw CLI command
./scripts/openclaw.sh cli sessions list
```

The dedicated browser intentionally does not reuse the normal Chrome profile,
cookies, saved passwords, or extensions. Chrome for Testing may ask for
`Chromium Safe Storage`; deny or dismiss that prompt unless encrypted browser
credential storage is intentionally needed for this isolated profile. The
launcher uses Chrome's mock test keychain so new isolated runs do not need that
prompt.

The browser includes a local **Model Guide** button. It explains each installed
model's strengths and weaknesses, shows the sampled benchmark result, and adds
short descriptions to the model picker. Descriptive aliases make the intended
choice visible even before opening the full guide.

## Verified Local Loop

The browser fixture proof ran through the real OpenClaw Gateway, local
`qwen3-coder:30b`, the native `local_browser_task` plugin, Local Action Agent,
and Screen Agent. The agent called the plugin and clicked the requested test
button; an independent Chrome DevTools Protocol check observed the resulting
`Clicked Test Button` state.

The fuller integration harness also completed a four-action flow (type, select,
scroll, submit) and independently verified the resulting DOM values and scroll
position:

```sh
cd ../local-action-agent
.venv/bin/python scripts/verify_local_browser_loop.py --runner openclaw-plugin
```

## Public/Private Boundary

Commit source, examples, tests, and architecture docs. Do not commit:

- `~/.openclaw` state, auth tokens, or session databases;
- the isolated browser profile;
- `local-action-agent/config/policy.toml`;
- workspace `MEMORY.md` and `memory/` entries containing learned context;
- raw Screen Agent traces or screenshots;
- normal browser profiles, cookies, or keychain data.

## Upstream Documentation

- [Control UI](https://docs.openclaw.ai/web/control-ui)
- [Sessions and sidebar](https://docs.openclaw.ai/web/control-ui/sessions-and-sidebar)
- [Control UI feature reference](https://docs.openclaw.ai/web/control-ui/feature-reference)
- [Agent workspace](https://docs.openclaw.ai/agent-workspace)
- [Memory configuration](https://docs.openclaw.ai/reference/memory-config)
- [Where data lives](https://docs.openclaw.ai/help/faq/where-things-live-on-disk)
- [Managed worktrees](https://docs.openclaw.ai/concepts/managed-worktrees)
- [Tool plugins](https://docs.openclaw.ai/plugins/tool-plugins)
