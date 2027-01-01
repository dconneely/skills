---
ownership: authored
---

# Antigravity CLI

Facts about Antigravity CLI (`agy`) that its documentation omits or states ambiguously. The
documentation is at <https://antigravity.google/docs/permissions.md> and
<https://antigravity.google/docs/sandbox.md>; read it first, and use these facts where it is silent
or wrong.

## Contents

- Starting it
- User-level configuration
- Non-interactive permissions
- Output
- Settings file
- Command rules
- Sandbox file access
- Agent tools

## Starting it

- A non-interactive run with a full log, `PROMPT` being the prompt as one argument:

  ```sh
  agy --model MODEL --dangerously-skip-permissions --add-dir DIR --settings FILE \
    --output-format stream-json --print-timeout 900s -p PROMPT </dev/null
  ```

  `agy models` lists the model names. The same command without `--dangerously-skip-permissions` and
  `--settings` runs under the global settings. (agy 1.6.4, Windows, 2026-12-29; observed)

- On Windows a prompt argument longer than the command-line limit of about 32,000 characters stops
  the process from starting: a 40,000-character prompt failed with
  `[WinError 206] The filename or extension is too long`. Send a long prompt on stdin instead, as
  one line, with `-p ""` (`-p` needs an argument) and both formats set to `stream-json`:

  ```sh
  agy --model MODEL --input-format stream-json --output-format stream-json \
    --print-timeout 900s -p "" <PROMPT.ndjson
  ```

  where `PROMPT.ndjson` holds `{"event":"user","message":{"role":"user","content":"PROMPT"}}`. The
  run ends when stdin closes. (agy 1.6.4, Windows, 2026-12-29; observed)

- With stdin left open, `agy -p` answered normally. Redirect it from the null device anyway
  (`stdin=subprocess.DEVNULL` in Python), as for any agent CLI. (agy 1.6.4, Windows, 2026-12-29;
  observed)
- `--print-timeout` stops the run and returns the partial response, with exit status 3 and an
  `AGY_ERROR` line whose `status` is `DEADLINE_EXCEEDED` and `reason` is `print_timeout`. (agy
  1.6.4, Windows, 2026-12-29; observed) A provider quota failure also exits with status 3, with
  `RESOURCE_EXHAUSTED`, so tell them apart by the status. (agy 1.6.7, Windows, 2027-01-01; observed)
- In a terminal, agy first asks whether to trust a new folder. With `--sandbox --mode accept-edits`
  it then wrote files without asking, but asked before `git log` and `git show`. One whole-line
  `command(regex:...)` allow rule in a `--settings` file, covering read-only Git commands and the
  tests, let two reviews finish without a prompt. Herdr 0.9.5 reported agy as `idle` while it waited
  for approval of a command. (agy 1.6.7, Windows, 2027-01-01; observed)
- `herdr agent start` refused an idle pane with `agent_pane_busy` where PowerShell runs through a
  Scoop shim. `herdr pane run` with the `agy` command, then `herdr agent rename`, worked. (agy
  1.6.7, Herdr 0.9.5, Windows, 2027-01-01; observed)
- Without `--add-dir`, agy used its working directory as the workspace and wrote there. (agy 1.6.4,
  Windows, 2026-12-29; observed)
- On Windows, give `--add-dir` a path as `D:/...` or `D:\...`. One as `/d/...` was dropped without
  an error, and the run went on without that directory. (agy 1.6.6, Windows, 2027-01-01; observed)

## User-level configuration

- agy loads `~/.gemini/GEMINI.md` wherever the session runs, and lists the user's skills to the
  model, with or without `--disable-slash-commands`; no flag stops either. Asked which instruction
  files it was given, it answered none although it had followed that file: ask about the file's
  content instead. (agy 1.6.4, Windows, 2026-12-29; observed)
- agy reads skills from `~/.agents/skills/` as well as `~/.gemini/antigravity-cli/skills/`: with a
  link only in the first, it listed the skill, loaded it through `/<skill-name>` and read its
  references. It lists a skill in both folders once, from its own. (agy 1.6.4, Windows, 2026-12-29;
  observed)
- agy honours `disable-model-invocation: true`: such skills are left out of the skill list the model
  sees, but a prompt starting with `/<skill-name>` loads its `SKILL.md`. (agy 1.6.4, Windows,
  2026-12-29; observed) A request matching one's description did not load it, but one that named it
  ("Use the NAME skill to ...") made the model find its `SKILL.md` in `~/.agents/skills/` and read
  it, in two of two runs. (agy 1.6.6, Windows, 2027-01-01; observed)
- The user's MCP servers are offered to the model too. Under `-p` without
  `--dangerously-skip-permissions`, a call to one is refused, as headless mode cannot ask for the
  `mcp` permission, and the run can end there with an empty answer, exit status 0, `status`
  `SUCCESS` and the refusal in the `result` event's `denied_actions`; stderr says
  `no output produced`. Treat that as a setup failure and rerun, or allow the server. (agy 1.5.22,
  Windows, 2026-12-06; observed)
- Under `--disable-slash-commands`, an explicit read of a file under `--add-dir` still succeeds.
  (agy 1.6.4, Windows, 2026-12-29; observed)

## Non-interactive permissions

- agy's file tools read any path the user can, outside the workspace and every `--add-dir` included,
  with or without `--dangerously-skip-permissions`, and even with `"allowNonWorkspaceAccess": false`
  in the `--settings` file. A `read_file(<path>)` deny rule there refused the read with
  `Permission denied for read_file(<path>). Matches user-configured deny rule.` Deny every path the
  run must not see, or keep it outside every directory the user can read. (agy 1.6.4, Windows,
  2026-12-29; observed)
- An allow list restricts nothing: a command missing from it ran without a prompt under
  `--dangerously-skip-permissions`, and in the sandbox without that flag. A deny rule refuses the
  command either way and is reported to the model, which carries on; block with deny rules. The
  refusal reads `Permission denied for command(<command>). Matches user-configured deny rule.`, with
  `unsandboxed(<command>)` in place of `command(<command>)` when the sandbox is off. (agy 1.6.4,
  Windows, 2026-12-29; observed)
- `--settings` replaces the global permission lists: a command that a global deny rule refused was
  let through with a file whose only rule denied another. In the file, `command(git tag)` did not
  refuse `git tag --list`, and `command(regex:git tag.*)` did: write the rules as regular
  expressions, and check that they refuse. (agy 1.6.6, Windows, 2027-01-01; observed)
- A global `enableTerminalSandbox` still applies under `--settings`, even with
  `"enableTerminalSandbox": false` in the file: in three of three runs `gh` could not read its own
  configuration file, `Access is denied`. (agy 1.6.6, Windows, 2027-01-01; observed) On agy 1.6.4
  the same key had turned the sandbox off, so check with a command that the sandbox breaks.
- With the sandbox on, `sh` cannot start on Windows: `sh hello.sh` exited with status 1 and no
  output. (agy 1.6.4, Windows, 2026-12-29; observed)
- `rg` without a path reads its input, which never closes: agy moves it to a background task, waits
  for it until `--print-timeout`, then stops it and exits with status 3. Deny it. `ls -R` hung in
  the same way with the sandbox off, in two of two runs in a small workspace, and returned at once
  with it on. (agy 1.6.4, Windows, 2026-12-29; observed)

## Output

- The default `text` output holds only the final answer. With `--output-format stream-json`, each
  tool call is a `step_update` event (`tool_name`, `tool_info.parameters`), reported as it starts,
  so a call that hung is still listed; the final answer is in the `result` event, with its `status`
  and `usage`. The `init` event lists the model, working directory and tools. A call's updates share
  a `step_index`; two identical commands differ only in it. (agy 1.6.4, Windows, 2026-12-29;
  observed)

  ```sh
  jq -rR 'fromjson? | select(.event == "result") | .result.response' LOG
  jq -rR 'fromjson? | .step_update? | select(.step_type == "tool" and .state == "ACTIVE") | "\(.tool_name) \(.tool_info.parameters | tostring)"' LOG
  jq -rR 'fromjson? | .step_update? | select(.step_type == "tool" and .state == "ERROR") | .tool_info.error.message // tostring' LOG
  ```

  (agy 1.6.4, Windows, 2026-12-29; observed)

- agy reads its own session's step logs under `.system_generated/`, outside the workspace; a check
  for reads outside the workspace has to allow for them. It read a long command output back from
  there. (agy 1.6.6, Windows, 2027-01-01; observed)

## Settings file

- The settings are in `~/.gemini/antigravity-cli/settings.json`, with rules in `permissions.allow`,
  `permissions.ask` and `permissions.deny`. (agy 1.5.15, Windows, 2026-11-23; observed)
- agy's own file tools refuse to read its settings file ("Matches hardcoded system protection
  boundary rule"), so another agent or the owner has to edit it. (agy 1.6.6, Windows, 2027-01-01;
  observed)
- agy rewrites the file when it restarts: it reorders the permission lists and writes `&` as
  `\u0026`, so an edit by exact text replacement fails afterwards. Edit it by parsing and
  re-serialising the JSON. (agy 1.5.15, Windows, 2026-11-23; observed)
- `unsandboxed(...)` rules apply only to business and enterprise accounts; other accounts ignore
  them with a warning, and `command(...)` rules are the ones to use. (agy 1.5.15, Windows,
  2026-11-23; docs)

## Command rules

- A `command(regex:...)` rule has to match the whole command line: a deny pattern written as
  `(^|[;&| ])git stash( |$)` did not refuse `git stash list`, while patterns written over the whole
  line did match. The documentation also describes per-token anchoring, which this contradicts. (agy
  1.6.4, Windows, 2026-12-29; observed)
- The regular-expression flavour is not documented, but `(?i)` works: a deny rule for
  `regex:(?i)GIT TAG.*` refused `git tag --list`. (agy 1.6.4, Windows, 2026-12-29; observed)
- A `command(...)` allow rule skips the approval prompt; it gives the sandbox no extra file access.
  The agent runs a command sandboxed first and, when that fails, can retry it outside the sandbox,
  which an allow rule lets through without a prompt: `sh hello.sh` failed and then ran. A command
  that cannot work inside the sandbox therefore fails once on every use. (agy 1.6.4, Windows,
  2026-12-29; observed)
- Changes to command allow rules took effect without a restart. (agy 1.5.15, Windows, 2026-11-23;
  observed)
- Deny and ask rules took effect only after agy was restarted. A whole-line deny rule,
  `regex:(.*[;&| ])?git(\.exe)?( -[Cc] [^ ]+)* push( .*)?`, refused `git push --help`,
  `Write-Output probe; git push --help` and `git -C . push --help`, the last of which no literal
  `command(git push)` rule can match. The refusal reads
  `Permission denied for command(<command>). Matches user-configured deny rule.` and does not name
  the rule. An ask rule of the same form prompted for `Write-Output probe; ri -WhatIf <file>`, which
  no literal rule in the list matched; before it was added, `Remove-Item -WhatIf <file>` ran without
  a prompt. (agy 1.5.15, Windows, 2026-11-24; observed)
- Declining an approval prompt cancels the command and ends the agent's turn; the agent waits for
  new input. (agy 1.5.15, Windows, 2026-11-24; observed)

## Sandbox file access

- `read_file(<path>)` and `write_file(<path>)` allow rules give the sandbox read-only or read-write
  access to a folder and everything under it. Write paths with forward slashes. (agy 1.5.15,
  Windows, 2026-11-23; observed; `read_file` again on agy 1.6.4, 2026-12-29)
- New `read_file` and `write_file` rules took effect only after agy was restarted and the session
  resumed. (agy 1.5.15, Windows, 2026-11-23; observed)

## Agent tools

- The agent had no tool to fetch a URL's raw content, only web search, despite a `read_url(...)`
  rule in its settings for that site. The `init` event lists `read_url_content` and other tools that
  the model said it did not have, so ask the model. (agy 1.6.6, Windows, 2027-01-01; observed)
