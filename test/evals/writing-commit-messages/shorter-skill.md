---
name: writing-commit-messages
description: >-
  Draft a commit message from staged, local or branch changes in a set Conventional Commits shape,
  changed only where the repository's agent instructions or commit-message validation require
  otherwise. Use when asked to write or improve a commit message, or before making a commit.
---

# Writing Commit Messages

1. Read the changes the user named, otherwise the staged ones (`git diff --cached`), otherwise the
   unstaged ones.
2. Look for a format that overrides the shape below: one that `AGENTS.md` or its equivalent
   requires, a `commit-msg` hook, or commitlint configuration (`commitlint.config.*`,
   `.commitlintrc*` or a `commitlint` key in `package.json`), which can have its own list of types.
   Change only the parts of the shape that it contradicts.
3. Reply with the message in a code block. For unrelated changes, give one message for each group
   and recommend separate commits. Stage and commit nothing unless asked.

## Message Shape

- Subject: `type: subject`, starting in lower case, or `type(ISSUE-KEY): subject` for a `feat` or
  `fix` with a known issue. An issue is known when the user names it, or when the branch name
  carries it and the rest of that name describes this change.
- Type: `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `refactor`, `revert`, `style` or
  `test`.
- Body: a blank line, then `-` bullets in sentence case without a closing full stop, wrapped at 72
  characters. Give the reason and any measurements you were told or can see. With none to give, one
  bullet is enough.
- Changes are in the imperative, and evidence in the past tense.
- Trailer: `Refs: ISSUE-KEY` for a `feat` or `fix` with a known issue.

```text
fix(ISSUE-XXXX): reject child updates without a parent reference

- Return a validation error when the parent reference is missing,
  because an orphaned child cannot be reconciled later
- Tried a database constraint first; it rejected legacy rows

Refs: ISSUE-XXXX
```
