---
ownership: authored
---

# Claude Code

Facts about Claude Code (`claude`) that its documentation omits or states ambiguously. Read the
documentation first: [headless use](https://code.claude.com/docs/en/headless),
[CLI reference](https://code.claude.com/docs/en/cli-reference),
[permissions](https://code.claude.com/docs/en/permissions) and
[settings](https://code.claude.com/docs/en/settings).

## Contents

- Starting it
- User-level configuration
- Permissions
- Output
- Native subagents

## Starting it

- A non-interactive run that leaves out user-level configuration and keeps a full log:

  ```sh
  claude -p --model MODEL --setting-sources project,local --disable-slash-commands \
    --no-session-persistence --permission-mode acceptEdits \
    --output-format stream-json --verbose --allowedTools TOOLS \
    --add-dir DIR -- "$(cat PROMPT_FILE)" </dev/null
  ```

  (claude 2.1.358, Windows, 2026-12-29; observed)

- With stdin left open, `claude -p` waits 3 seconds and prints a warning that starts
  `Warning: no stdin data received in 3s, proceeding without it.` before starting; redirecting stdin
  from the null device skips it. (claude 2.1.358, Windows, 2026-12-29; observed)
- A prompt placed after a flag that takes several values (`--allowedTools`, `--disallowedTools`,
  `--add-dir`) is refused before the run starts, with exit status 1 and
  `"<prompt>" was read as a value of --allowedTools, not as a prompt`. Put `--` before the prompt.
  (claude 2.1.358, Windows, 2026-12-29; observed)
- There is no timeout flag; enforce the time limit and stop the process tree from outside.
  `--max-budget-usd` caps the spend of a `-p` run. (claude 2.1.358, Windows, 2026-12-29; docs)
- `--bare` needs `ANTHROPIC_API_KEY` or an `apiKeyHelper`: on a subscription sign-in it prints
  `Not logged in · Please run /login` and exits with status 1. Its `--help` says that it also skips
  `CLAUDE.md` discovery. (claude 2.1.358, Windows, 2026-12-29; observed)
- A built-in command works as the prompt of a `-p` run if `--disable-slash-commands` is left out:
  `/code-review high main...HEAD` reviewed the branch in 12 of 12 runs on `claude-haiku-5-5`. It
  gave its findings in the final answer, and used neither subagents nor `ReportFindings`. (claude
  2.1.358, Windows, 2027-01-01; observed)

## User-level configuration

- `--setting-sources project,local` leaves out `~/.claude/CLAUDE.md`, `~/.claude/rules/`, user
  settings and user plugins, keeps the OAuth sign-in and still loads the repository's `CLAUDE.md`,
  but only for a session whose working directory is outside the home directory. Below it,
  `~/.claude/CLAUDE.md` and `~/.claude/rules/` still load, without their imports. On Windows the
  default temporary directory is below the home directory, so set `TMPDIR` to a directory outside
  it. (claude 2.1.358, Windows, 2026-12-29; observed)
- A working directory under Claude Code's own `%TEMP%\claude\` tree loaded no project `CLAUDE.md`,
  with or without `--setting-sources`; one elsewhere under `%TEMP%` did. (claude 2.1.358, Windows,
  2026-12-29; observed)
- `--safe-mode` leaves out user and project `CLAUDE.md`, user skills, plugins and hooks wherever the
  session runs, and keeps the OAuth sign-in. Built-in skills stay unless `--disable-slash-commands`
  is added too. The `init` event still lists the plugins. (claude 2.1.358, Windows, 2027-01-01;
  observed)
- `--disable-slash-commands` leaves out every skill, built-in ones included. An explicit `Read` of a
  file under `--add-dir` still succeeds, so a `SKILL.md` can be given to the agent by path. (claude
  2.1.358, Windows, 2026-12-29; observed)
- A skill that the agent calls arrives as a new user message holding the text of its `SKILL.md`,
  then `ARGUMENTS:` and the arguments of the call. An instruction there to end with a report also
  ended the turn, with the calling skill's steps undone. (claude 2.1.358, Windows, 2026-12-31;
  observed)

## Permissions

- On Windows, the agent runs shell commands through its PowerShell tool as well as `Bash`, so an
  allowed command needs both forms: `Bash(sh tools/x.sh),PowerShell(sh tools/x.sh)`. With only the
  `Bash` form, the PowerShell call was refused. Probe with a command that is not read-only:
  `git status` runs with no allow rule at all. (claude 2.1.358, Windows, 2026-12-29; observed)
- `--add-dir` lets the agent read a directory, not write to it. To allow writing, add an `Edit` rule
  with the path from the root, such as `Edit(//d/work/out/**)` for `D:\work\out`; a `Write(...)`
  rule with a path had no effect. (claude 2.1.358, Windows, 2026-12-31; observed)
- An allow rule for `python -m unittest:*` refused `python -B -m unittest`. Agents add flags of
  their own like this, so allow the variants the model uses. (claude 2.1.358, Windows, 2026-12-29;
  observed) For a script, `PowerShell(python *tool.py*)` also allowed its full path and `-I`. A
  command that changed directory first was still refused. (claude 2.1.358, Windows, 2027-01-01;
  observed)
- A `--disallowedTools` rule for `PowerShell(git tag:*)` refused the whole compound command
  `git --version; git tag --list`, with
  `Permission to use PowerShell with command <command> has been denied.` (claude 2.1.358, Windows,
  2026-12-29; observed)
- With only `Skill,Read(./**)` approved, `Write` still succeeded into the session's auto-memory
  folder, `~/.claude/projects/<workspace path>/memory/`, when asked to note something down; writes
  elsewhere outside the workspace were refused. The folder is per working directory, so fresh
  workspaces do not share it, but it is on the user's disk. `--setting-sources project,local` and
  `--no-session-persistence` did not prevent it; `--help` lists auto-memory among what `--bare`
  skips. (claude 2.1.358, Windows, 2026-12-29; observed)
- `ListAgents` needs no approval: in a `-p` run it returned the user's other Claude Code sessions,
  which an answer can then quote. Remove it with `--disallowedTools` when answers must not depend on
  the machine. (claude 2.1.358, Windows, 2026-12-29; observed)

## Output

- Under `-p`, `--output-format stream-json` needs `--verbose`, or the run stops with
  `Error: When using --print, --output-format=stream-json requires --verbose`. (claude 2.1.358,
  Windows, 2026-12-29; observed)
- In the `stream-json` log, tool calls are `tool_use` blocks in `assistant` events (`name`,
  `input`); refused or failed calls are `tool_result` blocks with `is_error: true` in `user` events;
  the final answer and cost are in the last `result` event (`result`, `total_cost_usd`). The
  `system` `init` event lists the loaded `skills` and `tools`. (claude 2.1.358, Windows, 2026-12-29;
  observed)

  ```sh
  jq -rRn '[inputs | fromjson? | select(.type == "result")] | last | .result' LOG
  jq -rR 'fromjson? | select(.type == "assistant") | .message.content[] | select(.type == "tool_use") | "\(.name) \(.input | tostring)"' LOG
  jq -rR 'fromjson? | select(.type == "user") | .message.content[]? | select(.type == "tool_result" and .is_error == true) | .content | tostring' LOG
  ```

  (claude 2.1.358, Windows, 2026-12-29; observed)

- A `-p` run that starts a background subagent writes a `result` event when the agent first stops to
  wait, and another after the subagent finishes, so the first holds an unfinished answer. Read the
  last one; its cost covers the whole run. A subagent's own events are in the same log, with
  `parent_tool_use_id` set. (claude 2.1.358, Windows, 2026-12-29; observed)

## Native subagents

- In a `-p` run, a background subagent's completion notice held its final report. The output file
  named when it was launched was empty when read after completion, so a workflow that must keep the
  report verbatim, such as a review ledger, saves it from the notice. (claude 2.1.358, Windows,
  2026-12-29; observed)
