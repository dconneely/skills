---
ownership: authored
---

# Antigravity CLI

Facts about Antigravity CLI (`agy`) that its documentation omits or states ambiguously. The
documentation is at <https://antigravity.google/docs/permissions.md> and
<https://antigravity.google/docs/sandbox.md>; read it first, and use these facts where it is silent
or wrong.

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
