---
ownership: authored
---

# Copilot CLI

Read GitHub's [CLI guide][guide], [command reference][commands] and [configuration guide][config]
first, then consult the installed build's documentation and native tool schemas. The tool names
below address the agent's native interface; they are not shell commands or hosted-review APIs.

## Native delegation

- In the checked build, native `task` requests can use the `code-review` agent. Its review role is
  not a filesystem-enforced read-only sandbox. Per-agent tool availability and actual reads or
  execution must be checked separately. (Copilot CLI 1.0.120, macOS, 2026-12-09; observed)
- Use the current task schema when setting `agent_type` and `mode`. Keep configured model defaults
  unless the user explicitly requests overrides: omit `model`, `reasoning_effort` and
  `context_tier`. `/subagents` configures per-agent defaults. These interfaces are documented in the
  checked build; do not assume another agent runtime has the same schema. (Copilot CLI 1.0.120,
  macOS, 2026-12-09; docs)
- A synchronous task can return its report without an agent ID. Retain that result directly rather
  than inventing an ID. A long synchronous launch can continue in the background and supply an ID.
  (Copilot CLI 1.0.120, macOS, 2026-12-09; observed)
- For a background task, wait for its completion notification, then read it with `read_agent` using
  its supplied ID. Do not poll or list agents to rediscover a known ID. (Copilot CLI 1.0.120, macOS,
  2026-12-09; docs)
- `write_agent` rejected a follow-up to a synchronous task because it supports background agents
  only. A replacement task starts another paid session and needs remaining approved budget. (Copilot
  CLI 1.0.120, macOS, 2026-12-09; observed)
- One reviewer reported a mistyped head commit. Its actual inspection command and output proved it
  read the correct target; the coordinator preserved the report and recorded a separate correction.
  A current checkout alone cannot establish what a reviewer read. (Copilot CLI 1.0.120, macOS,
  2026-12-09; observed)
- Initial Git commands from outside the target repository failed and recovered with explicit
  `git -C` paths. One parent-directory instruction-file metadata search exceeded the intended scope;
  inspected source-read traces showed no off-target source reads. Rooted paths, named instruction
  files and recorded scope warnings are necessary checks, not enforced permissions. (Copilot CLI
  1.0.120, macOS, 2026-12-09; observed)

## Interactive commands and processes

- `/review [additional instructions]` starts interactive code review. It is not the native `task`
  tool, and the checked build does not document `/review --base` syntax. (Copilot CLI 1.0.120,
  macOS, 2026-12-09; docs)
- In a non-interactive `-p` run, `/evaluate-agent-instructions` in the prompt was treated as a model
  request, not a user slash invocation: the skill tool refused the explicit-only skill. Removing
  `disable-model-invocation` let the same prompt load it as `agent-invoked`. This does not test the
  interactive slash interface. (Copilot CLI 1.0.122, macOS, 2026-12-10; observed)
- The bundled subprocess runner supports Claude Code, Antigravity CLI and OpenCode, not `copilot`;
  do not pass `copilot` to the runner or invent flags. The `-p` run above shows that a separate
  non-interactive Copilot process starts and can load a skill, but no procedure for delegating a
  task or review to one has been checked. Running one requires an explicitly approved procedure
  checked against its current CLI documentation. (Copilot CLI 1.0.120 and 1.0.122, macOS, 2026-12-09
  and 10; observed)

[guide]: https://docs.github.com/en/copilot/how-tos/copilot-cli
[commands]: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference
[config]:
  https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/configure-copilot-cli
