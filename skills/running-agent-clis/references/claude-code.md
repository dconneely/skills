---
ownership: authored
---

# Claude Code

Facts about Claude Code (`claude`) that its documentation omits or states ambiguously. Read the
documentation first: [headless use](https://code.claude.com/docs/en/headless),
[CLI reference](https://code.claude.com/docs/en/cli-reference),
[permissions](https://code.claude.com/docs/en/permissions) and
[settings](https://code.claude.com/docs/en/settings).

## Starting it

- A non-interactive run that leaves out user-level configuration and keeps a full log:

  ```sh
  claude -p --model MODEL --setting-sources project,local --disable-slash-commands \
    --no-session-persistence --permission-mode acceptEdits \
    --output-format stream-json --verbose --allowedTools TOOLS \
    --add-dir DIR -- "$(cat PROMPT_FILE)" </dev/null
  ```

  (claude 2.1.330, Windows, 2026-11-22; observed)

- With stdin left open, `claude -p` waits 3 seconds and prints a warning before starting;
  redirecting stdin from the null device skips it. (claude 2.1.330, Windows, 2026-11-22; observed)
- `--` is needed before the prompt whenever a flag that takes several values (`--allowedTools`,
  `--disallowedTools`, `--add-dir`) comes before it, or the prompt is taken as one of those values.
  (claude 2.1.330, Windows, 2026-11-22; observed)
- There is no timeout flag; enforce the time limit and stop the process tree from outside. (claude
  2.1.330, Windows, 2026-11-22; observed)
- `--bare` needs `ANTHROPIC_API_KEY` or an `apiKeyHelper`, so it fails on a subscription sign-in,
  and it skips the repository's `CLAUDE.md`. (claude 2.1.330, Windows, 2026-11-22; observed)

## User-level configuration

- `--setting-sources project,local` leaves out `~/.claude/CLAUDE.md`, `~/.claude/rules/`, user
  settings and user plugins while keeping the OAuth sign-in, and still loads the repository's
  `CLAUDE.md`, but only for a session whose working directory is outside the home directory. Below
  it, `~/.claude/CLAUDE.md` and `~/.claude/rules/` still load, without their imports. On Windows,
  `mktemp -d` is below the home directory, so set `TMPDIR` to a directory outside it. (claude
  version not recorded, Windows, 2026-11-29; observed)
- `--disable-slash-commands` leaves out every skill, and an explicit `Read` of a file under
  `--add-dir` still succeeds, so a `SKILL.md` can be given to the agent by path. (claude 2.1.330,
  Windows, 2026-11-22; observed)

## Permissions

- On Windows, the agent runs shell commands through its PowerShell tool as well as `Bash`, so an
  allowed command needs both forms: `Bash(sh tools/x.sh),PowerShell(sh tools/x.sh)`. (claude version
  not recorded, Windows, 2026-11-28; observed)
- Agents add flags of their own to allowed commands: Sonnet ran `python -B -m unittest`, which an
  allow rule for `python -m unittest:*` refused, and a command that set `PYTHONDONTWRITEBYTECODE`
  first was refused too. Allow the variants the model uses. (claude version not recorded, Windows,
  2026-11-28; observed)
- A `--disallowedTools` rule for `PowerShell(gh auth:*)` refused `gh auth status` inside a compound
  command. (claude 2.1.330, Windows, 2026-11-22; observed)

## Output

- Under `-p`, `--output-format stream-json` needs `--verbose`. (claude 2.1.330, Windows, 2026-11-22;
  observed)
- In the `stream-json` log, tool calls are `tool_use` blocks in `assistant` events (`name`,
  `input`); refused or failed calls are `tool_result` blocks with `is_error: true` in `user` events;
  the final answer and cost are in the `result` event (`result`, `total_cost_usd`). (claude 2.1.330,
  Windows, 2026-11-22; observed)

  ```sh
  jq -rR 'fromjson? | select(.type == "result") | .result' LOG
  jq -rR 'fromjson? | select(.type == "assistant") | .message.content[] | select(.type == "tool_use") | "\(.name) \(.input | tostring)"' LOG
  jq -rR 'fromjson? | select(.type == "user") | .message.content[]? | select(.type == "tool_result" and .is_error == true) | .content | tostring' LOG
  ```

  (claude version not recorded, Windows, 2026-11-28; observed)
