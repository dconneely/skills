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
- `bash` patterns match case-insensitively, and a matching deny overrode a matching allow placed
  before it (whether order or deny precedence decides was not tested): with `"git log*": "allow"`
  followed by `"*-O*": "deny"` (meant for `git grep -O`), `git log --all --oneline` was refused,
  while `git log --all --format=medium` ran. A deny pattern such as `*|*` or `*>*` also refuses a
  `git grep -E` alternation and a `--format` holding `<%ae>`, so the model loses pattern searches
  across history. Deny an option by its exact spelling with a space before it (`* -O *`), not by a
  bare fragment; that pattern needs `* -O` beside it for the option as the last word, and also
  refuses `-o`. (opencode 2.3.2, Windows, 2026-12-13; observed) Likewise `"git -c*": "deny"`, meant
  for `git -c key=value`, refused `git -C <path>`; allowing `git -C <exact path> <subcommand>*` in
  both slash styles, quoted and unquoted, before a catch-all `*` deny let them run. (opencode
  version not recorded, Windows, 2026-12-14; observed)
- A tool the log calls `execute` runs JavaScript that calls OpenCode's own tools. With `bash`,
  `edit`, `webfetch` and `external_directory` denied, `fetch` in it failed with
  `Permission denied: webfetch` and it offered no shell, write or edit tool. It still reached
  `session_rename`, `session_move` and `worktree_create`, which no `permission` key covered, and one
  run created a Git worktree under OpenCode's data folder, outside the workspace. Check that folder
  after a batch of runs. (opencode 2.3.2, Windows, 2026-12-16; observed)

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
