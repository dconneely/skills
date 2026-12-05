---
ownership: authored
---

# Antigravity CLI

Facts about Antigravity CLI (`agy`) that its documentation omits or states ambiguously. The
documentation is at <https://antigravity.google/docs/permissions.md> and
<https://antigravity.google/docs/sandbox.md>; read it first, and use these facts where it is silent
or wrong.

## Starting it

- A non-interactive run with a full log, `PROMPT` being the prompt as one argument:

  ```sh
  agy --model MODEL --dangerously-skip-permissions --add-dir DIR --settings FILE \
    --output-format stream-json --print-timeout 900s -p PROMPT </dev/null
  ```

  `agy models` lists the model names. (agy 1.5.14, Windows, 2026-11-22; observed)

- With stdin left open, `agy -p` blocked for more than 300 seconds; redirect stdin from the null
  device (`stdin=subprocess.DEVNULL` in Python, whose child processes otherwise inherit an open
  pipe). (agy 1.5.14, Windows, 2026-11-22; observed)
- `--print-timeout` sets a time limit for the run. (agy 1.5.14, Windows, 2026-11-22; observed)
- Without `--add-dir`, agy writes into its own state directory instead of the workspace. (agy
  version not recorded, Windows, 2026-11-28; observed)
- Paths given to agy on Windows take the `D:/...` form, not `/d/...`. (agy 1.5.14, Windows,
  2026-11-22; observed)
- A provider quota failure exits with status 3 and `RESOURCE_EXHAUSTED`. (agy 1.5.14, Windows,
  2026-11-22; observed)

## User-level configuration

- agy loads `~/.gemini/GEMINI.md` and its skills wherever the session runs, with or without
  `--disable-slash-commands`; no flag stops either. (agy version not recorded, Windows, 2026-11-28;
  observed)
- Under `--disable-slash-commands`, an explicit read of a file under `--add-dir` still succeeds.
  (agy 1.5.14, Windows, 2026-11-22; observed)

## Non-interactive permissions

- `--dangerously-skip-permissions` lets agy's file tools read any path the user can; deny rules in
  `--settings` govern shell commands, not file reads. Keep anything the run must not see outside
  every directory it can reach. (agy 1.5.14, Windows, 2026-11-22; observed)
- In a non-interactive run, an allow list ends the session at the first refused command, while a
  deny rule is reported to the model, which carries on; block with deny rules. (agy 1.5.14, Windows,
  2026-11-22; observed)
- `--settings` replaces the global permission lists but not other keys, so a global
  `enableTerminalSandbox` still applies unless the file turns it off; with the sandbox on, `sh`
  cannot start on Windows and external `gh api` calls fail. (agy version not recorded, Windows,
  2026-11-28; observed)
- Some commands never return in a non-interactive session and need deny rules: a recursive listing;
  `ls`, `dir`, `gci` or `Get-ChildItem` with a flag (`ls -a` hangs, `ls docs` does not); and `rg`
  without a path, which reads its input, and that input never closes. (agy version not recorded,
  Windows, 2026-11-28; observed)

## Output

- The default `text` output holds only the final answer. With `--output-format stream-json`, each
  tool call is a `step_update` event (`tool_name`, `tool_info.parameters`), reported as it starts,
  so a call that hung is still listed; the final answer is in the `result` event. (agy 1.5.14,
  Windows, 2026-11-22; observed)

  ```sh
  jq -rR 'fromjson? | select(.event == "result") | .result.response' LOG
  jq -rR 'fromjson? | .step_update? | select(.step_type == "tool" and .state == "ACTIVE") | "\(.tool_name) \(.tool_info.parameters | tostring)"' LOG
  jq -rR 'fromjson? | .step_update? | select(.step_type == "tool" and .state == "ERROR") | .tool_info.error.message // tostring' LOG
  ```

  (agy version not recorded, Windows, 2026-11-28; observed)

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
