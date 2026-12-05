---
ownership: authored
---

# OpenCode

Facts about OpenCode (`opencode`) that its documentation omits or states ambiguously. Read the
documentation first: [CLI](https://opencode.ai/docs/cli/) and
[permissions](https://opencode.ai/docs/permissions/). Its configuration has two schemas, a
`permission` object and a `permissions` array, which are not interchangeable; check which the
installed version reads.

## Starting it

- A non-interactive run: `opencode run --standalone --archived --auto -m PROVIDER/MODEL#VARIANT`,
  with the prompt as the last argument. `--archived` keeps the session out of the session list;
  `#VARIANT`, such as `#low`, sets the effort, but the log does not show whether it was applied.
  (opencode version not recorded, Windows, 2026-11-28; observed)
- On Windows it takes its working directory from the `PWD` environment variable, which `sh` sets;
  without `PWD` it works in the home directory. (opencode version not recorded, Windows, 2026-11-28;
  observed)

## User-level configuration and permissions

- Without `OPENCODE_DISABLE_CLAUDE_CODE=1`, it also loads `~/.claude/CLAUDE.md` and Claude Code's
  skills. (opencode version not recorded, Windows, 2026-11-28; observed)
- `OPENCODE_CONFIG` names a configuration file; a run limited to its workspace denies
  `external_directory` and every shell command except those the task needs. (opencode version not
  recorded, Windows, 2026-11-28; observed)
- `--auto` approves only what would otherwise prompt; deny rules still apply. (opencode version not
  recorded, any platform, 2026-12-05; docs)

## Output

- No filter for its structured output has been written yet, so a saved log holds the final answer
  alone, without tool calls. (opencode version not recorded, Windows, 2026-11-28; observed)
