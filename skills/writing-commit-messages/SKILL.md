---
name: writing-commit-messages
description: >-
  Draft a commit message from staged, local or branch changes in a set Conventional Commits shape,
  changed only where the repository's agent instructions or commit-message validation require
  otherwise. Use when asked to write or improve a commit message, or before making a commit.
---

# Writing Commit Messages

Draft a message specific enough to paste with minimal editing. Use the
[message shape](#message-shape) in every repository, departing from it only where the repository's
agent instructions require an incompatible format or its commit-message validation would reject the
message. Where the instructions leave part of the format open, the shape fills the gap. The
[content rules](#content-rules) always apply.

## Steps

1. Choose the changes to describe: the scope the user named, otherwise the staged changes
   (`git --no-pager diff --cached`), otherwise the unstaged changes and relevant untracked files.
   For a branch-wide message, find the base from the repository or pull request rather than assuming
   `main`, then read `git diff <base>...HEAD` and `git log <base>..HEAD`. Done when you have read
   the diff, or told the user there is nothing to describe.
2. Find what can override the shape:
   - a commit-message format the repository's agent instructions file (`AGENTS.md` or its
     equivalent) explicitly requires;
   - commit-message validation: a `commit-msg` hook in `.git/hooks/`, `.husky/` or
     `.pre-commit-config.yaml` (a hook at the `commit-msg` stage), and commitlint configuration
     (`commitlint.config.*`, `.commitlintrc*` or a `commitlint` key in `package.json`).

   Done when you know each requirement and rule they set, or that there is none.

3. Draft the message in the message shape, changing only the parts that the instructions' format
   contradicts or the validation would reject. Done when it follows the content rules, meets every
   requirement and rule from step 2, and every claim in it is supported by the diff or by evidence
   you have.
4. Return the message. Done when it is in your reply, and nothing is staged or committed that the
   user did not ask for.

## Content Rules

- The body carries what the diff cannot show: the reason for the change, its constraints, what was
  tried, including what did not work, and what was measured. The shape's short bullets are a
  minimum, not a limit.
- Write a change in the imperative, with its reason as a clause ("..., because ..."). Write evidence
  in the past tense, and a fact that stays true in the present: an imperative cannot report a
  measurement truthfully.
- Refer to another commit by what it changed, and to a release by its tag or version, not by commit
  ID; remove a reference the reader does not need. An ID tells the reader nothing without a lookup
  and is lost when history is rewritten. A message Git generates, such as a revert's "This reverts
  commit ...", keeps its ID.
- State a reason, performance result or compatibility guarantee only when the diff or evidence
  supports it. With no reason to give, one bullet saying what changed is enough: leave no blank or
  placeholder for the user to fill in, and ask for the reason in the reply if it matters.
- Cite an issue key when the user names it, or when the branch name carries it and the rest of the
  branch name describes the change; never when the change is unrelated to the branch's work. Leave
  the scope out rather than empty. Citing an issue does not mean the commit resolves it: add a
  keyword the tracker acts on, such as one that closes or moves the issue, only when asked.
- When the changes mix unrelated work, recommend separate commits and offer one message per group,
  leaving the index as it is. If the user wants one message, describe the main intent and name the
  other change.
- Mark a breaking change, with `!` or a `BREAKING CHANGE:` footer, only when it changes a supported
  contract, and state the migration.

## Message Shape

- Subject: `type(ISSUE-KEY): subject` for `feat` and `fix` with a known issue, otherwise
  `type: subject`. Start the subject in lower case. When its first word is a proper name or file
  name such as `Git` or `README`, put another word first ("fix: read the Git config once"), because
  commitlint's `config-conventional` preset rejects a subject that starts with a capital. A merge or
  revert keeps Git's own form.
- Type: one of `config-conventional`'s `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`,
  `refactor`, `revert`, `style` and `test`.
- Body: a blank line after the subject, then `-` bullets in sentence case without a closing full
  stop, wrapped at 72 characters.
- Trailer: `Refs: ISSUE-KEY`, on one line, for `feat` and `fix` with a known issue.

```text
feat(ISSUE-XXXX): reject child updates without a parent reference

- Return a validation error when the parent reference is missing,
  because an orphaned child cannot be reconciled later
- Leave the stored state unchanged when validation fails
- Tried a database constraint first; it rejected legacy rows that
  migrations still load

Refs: ISSUE-XXXX
```

## References

- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) - syntax,
  breaking-change notation and footers, when the shape above leaves them unclear.
