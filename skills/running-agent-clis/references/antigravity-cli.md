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

  `agy models` lists the model names. (agy 1.5.14, Windows, 2026-11-22; observed) The same command
  without `--dangerously-skip-permissions` and `--settings` runs under the global settings. (agy
  1.5.22, Windows, 2026-12-06; observed)

- On Windows a prompt argument longer than the command-line limit of about 32,000 characters stops
  the process from starting: a 30,000-character prompt ran and a 40,000-character one failed with
  `[WinError 206] The filename or extension is too long`. Send a long prompt on stdin instead, as
  one line, with `-p ""` (`-p` needs an argument) and both formats set to `stream-json`:

  ```sh
  agy --model MODEL --input-format stream-json --output-format stream-json \
    --print-timeout 900s -p "" <PROMPT.ndjson
  ```

  where `PROMPT.ndjson` holds `{"event":"user","message":{"role":"user","content":"PROMPT"}}`. The
  run ends when stdin closes. (agy 1.5.22, Windows, 2026-12-06; observed)

- With stdin left open, `agy -p` answered normally in two runs. Redirect it from the null device
  anyway (`stdin=subprocess.DEVNULL` in Python), since an earlier version blocked on it. (agy
  1.5.22, Windows, 2026-12-06; observed)
- `--print-timeout` stops the run and returns the partial response, with exit status 3 and an
  `AGY_ERROR` line whose `status` is `DEADLINE_EXCEEDED` and `reason` is `print_timeout`. A provider
  quota failure also exits with status 3, with `RESOURCE_EXHAUSTED`, so tell them apart by the
  status. (agy 1.5.22, Windows, 2026-12-06; observed; quota failure agy 1.5.14, 2026-11-22)
- Without `--add-dir`, agy used its working directory as the workspace and wrote there. (agy 1.5.22,
  Windows, 2026-12-06; observed)
- Paths given to agy on Windows take the `D:/...` form, not `/d/...`. (agy 1.5.14, Windows,
  2026-11-22; observed)

## User-level configuration

- agy loads `~/.gemini/GEMINI.md` wherever the session runs, with or without
  `--disable-slash-commands`, and the user's skills; no flag stops either. (agy 1.5.22, Windows,
  2026-12-06; observed)
- agy honours `disable-model-invocation: true`: such skills are left out of the skill list the model
  sees, a request matching one's description did not load it, and naming it in the prompt did not
  either, but a prompt starting with `/<skill-name>` loaded its `SKILL.md`. Without
  `--dangerously-skip-permissions`, reads of that skill's references, outside the workspace, were
  refused. (agy 1.5.32, Windows, 2026-12-16; observed)
- The user's MCP servers are offered to the model too. Under `-p` without
  `--dangerously-skip-permissions`, a call to one is refused, as headless mode cannot ask for the
  `mcp` permission, and the run can end there with an empty answer, exit status 0, `status`
  `SUCCESS` and the refusal in the `result` event's `denied_actions`; stderr says
  `no output produced`. Treat that as a setup failure and rerun, or allow the server. (agy 1.5.22,
  Windows, 2026-12-06; observed)
- Under `--disable-slash-commands`, an explicit read of a file under `--add-dir` still succeeds.
  (agy 1.5.14 and 1.5.22, Windows, 2026-12-06; observed)

## Non-interactive permissions

- `--dangerously-skip-permissions` lets agy's file tools read any path the user can, outside the
  workspace and every `--add-dir` included, unless a `read_file(<path>)` deny rule in `--settings`
  covers it: such a rule refused the read with
  `Permission denied for read_file(<path>). Matches user-configured deny rule.` Deny every path the
  run must not see, or keep it outside every directory the user can read. (agy 1.5.32, Windows,
  2026-12-16; observed) Version 1.5.14 ignored deny rules for file reads. (agy 1.5.14, Windows,
  2026-11-22; observed)
- Under `--dangerously-skip-permissions`, an allow list restricts nothing: a command missing from it
  ran without a prompt. A deny rule refuses the command and is reported to the model, which carries
  on with `Permission denied for command(<command>). Matches user-configured deny rule.`; block with
  deny rules. (agy 1.5.32, Windows, 2026-12-16; observed) Version 1.5.14 instead ended the session
  at the first command the allow list did not cover. (agy 1.5.14, Windows, 2026-11-22; observed)
  Without that flag, a command that no list matched ran in the sandbox, and a deny rule was again
  reported to the model, which carried on. (agy 1.5.22, Windows, 2026-12-06; observed)
- `--settings` replaces the global permission lists but not other keys, so a global
  `enableTerminalSandbox` still applies unless the file turns it off: with the global setting on,
  `gh api /zen` failed in the sandbox, unable to read gh's own configuration file, and with
  `"enableTerminalSandbox": false` in the `--settings` file it returned. (agy 1.5.32, Windows,
  2026-12-16; observed) With the sandbox on, `sh` cannot start on Windows: `sh hello.sh` exited with
  status 1 and no output. (agy 1.5.22, Windows, 2026-12-06; observed)
- `rg` without a path reads its input, which never closes: agy moves it to a background task, waits
  for it until `--print-timeout`, then stops it and exits with status 3. Deny it. `ls -a` and
  `ls docs` returned. (agy 1.5.22, Windows, 2026-12-06; observed) `ls -R` in a workspace of two
  files and a folder returned at once. (agy 1.5.32, Windows, 2026-12-16; observed) An earlier
  recursive listing, of an unrecorded tree, never returned. (agy version not recorded, Windows,
  2026-11-28; observed)

## Output

- The default `text` output holds only the final answer. With `--output-format stream-json`, each
  tool call is a `step_update` event (`tool_name`, `tool_info.parameters`), reported as it starts,
  so a call that hung is still listed; the final answer is in the `result` event, with its `status`
  and `usage`. The `init` event lists the model, working directory and tools. (agy 1.5.14 and
  1.5.22, Windows, 2026-12-06; observed)

  ```sh
  jq -rR 'fromjson? | select(.event == "result") | .result.response' LOG
  jq -rR 'fromjson? | .step_update? | select(.step_type == "tool" and .state == "ACTIVE") | "\(.tool_name) \(.tool_info.parameters | tostring)"' LOG
  jq -rR 'fromjson? | .step_update? | select(.step_type == "tool" and .state == "ERROR") | .tool_info.error.message // tostring' LOG
  ```

  (agy 1.5.22, Windows, 2026-12-06; observed)

- agy reads its own session's step logs under `.system_generated/`, outside the workspace; a check
  for reads outside the workspace has to allow for them. (agy 1.5.14, Windows, 2026-11-22; observed)

## Settings file

- The settings are in `~/.gemini/antigravity-cli/settings.json`, with rules in `permissions.allow`,
  `permissions.ask` and `permissions.deny`. (agy 1.5.15, Windows, 2026-11-23; observed)
- agy's own file tools refuse to read its settings file ("Matches hardcoded system protection
  boundary rule"), so another agent or the owner has to edit it. (agy 1.5.15, Windows, 2026-11-23;
  observed)
- agy rewrites the file when it restarts: it reorders the permission lists and writes `&` as
  `\u0026`, so an edit by exact text replacement fails afterwards. Edit it by parsing and
  re-serialising the JSON. (agy 1.5.15, Windows, 2026-11-23; observed)
- `unsandboxed(...)` rules apply only to business and enterprise accounts; other accounts ignore
  them with a warning, and `command(...)` rules are the ones to use. (agy 1.5.15, Windows,
  2026-11-23; docs)

## Command rules

- A `command(regex:...)` rule has to match the whole command line. A deny or ask pattern written as
  `(^|[;&| ])git push( |$)` never matched `git push --help` or `Remove-Item -WhatIf x`; allow
  patterns written as `^...$` over the whole line did match. The documentation also describes
  per-token anchoring, which these results contradict. (agy 1.5.15, Windows, 2026-11-23; observed)
- The regular-expression flavour is not documented, so whether `(?i)` works is unknown; spell out
  both cases with character classes instead. (agy 1.5.15, Windows, 2026-11-23; docs)
- A `command(...)` allow rule skips the approval prompt; it gives the sandbox no extra file access.
  The agent runs a command sandboxed first and, when that fails, retries it outside the sandbox
  (`BypassSandbox: true`), which an allow rule lets through without a prompt. A command that cannot
  work inside the sandbox therefore fails once on every use. (agy 1.5.15, Windows, 2026-11-23;
  observed)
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
  Windows, 2026-11-23; observed)
- New `read_file` and `write_file` rules took effect only after agy was restarted and the session
  resumed. (agy 1.5.15, Windows, 2026-11-23; observed)

## Agent tools

- The agent had no tool to fetch a URL's raw content, only web search, despite `read_url(...)` rules
  in its settings; another agent had to read the documentation pages for it. (agy 1.5.15, Windows,
  2026-11-23; observed)
