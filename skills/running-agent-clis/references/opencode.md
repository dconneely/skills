---
ownership: authored
---

# OpenCode

Facts about OpenCode (`opencode`) that its documentation omits or states ambiguously. Read the
documentation first: [CLI](https://opencode.ai/docs/cli/) and
[permissions](https://opencode.ai/docs/permissions/). Its configuration has had two schemas, a
`permission` object and a `permissions` array, which are not interchangeable; check which the
installed version reads.

## Starting it

- A non-interactive run with a full log:
  `opencode run --standalone --archived --auto --format json -m PROVIDER/MODEL#VARIANT PROMPT`.
  `--archived` keeps the session out of the session list; `#VARIANT`, such as `#low`, is accepted,
  but nothing in the log shows whether it was applied. (opencode 2.3.2, Windows, 2026-12-06;
  observed)
- On Windows it takes its working directory from the `PWD` environment variable when that is set,
  whatever the process's real working directory: with `PWD` set to the home directory, as a
  PowerShell session can carry it, a run started in the workspace worked in the home directory. Set
  `PWD` to the workspace or remove it; without it, the real working directory is used. (opencode
  2.3.2, Windows, 2026-12-06; observed)

## User-level configuration and permissions

- Without `OPENCODE_DISABLE_CLAUDE_CODE=1`, it also loads `~/.claude/CLAUDE.md` and Claude Code's
  skills. With it, OpenCode's own `~/.config/opencode/AGENTS.md` and the skills in
  `~/.agents/skills/` still load. (opencode 2.3.2, Windows, 2026-12-06; observed)
- The MCP servers in `~/.config/opencode/opencode.json` load even with `OPENCODE_CONFIG` set, and
  under `--auto` the model called them unprompted, returning the user's stored memories into the
  run. Setting `XDG_CONFIG_HOME` to an empty directory removed them and the user `AGENTS.md`; the
  provider sign-in, kept elsewhere, still worked. The skills in `~/.agents/skills/` still loaded.
  (opencode 2.3.2, Windows, 2026-12-06; observed)
- `OPENCODE_CONFIG` names a configuration file, and the `permission` object is the schema read. A
  run limited to its workspace sets `external_directory` to `deny` and denies every shell command
  except those the task needs. The `bash` key governs the tool the log calls `shell`. Under
  `--auto`, a denied command failed with `Permission denied: shell` and a read outside the workspace
  with `Permission denied: external_directory`, and the model carried on. (opencode 2.3.2, Windows,
  2026-12-06; observed)

## Output

- With `--format json`, each line is an event: `tool_use` events hold a finished tool call
  (`part.tool`, `part.state.status`, `part.state.input`, `part.state.error`); `text` events hold the
  answer (`part.text`); `step_finish` events hold each step's `part.cost` and `part.tokens`.
  (opencode 2.3.2, Windows, 2026-12-06; observed)
- `text` events include notes written between tool calls: 65 of 129 runs had more than one. Each
  step's `step_finish` has `part.reason` `tool-calls`, or `stop` for the last step, so the answer is
  the text after the last `tool-calls` step. A run stopped at the time limit has no `stop` step and
  no answer. (opencode 2.3.2, Windows, 2026-12-06; observed)

  ```sh
  jq -rR 'fromjson? | select(.type == "text") | .part.text' LOG
  jq -rR 'fromjson? | select(.type == "tool_use") | "\(.part.tool) \(.part.state.status) \(.part.state.input | tostring)"' LOG
  jq -rR 'fromjson? | select(.type == "tool_use" and .part.state.status == "error") | .part.state.error' LOG
  ```

  (opencode 2.3.2, Windows, 2026-12-06; observed)
