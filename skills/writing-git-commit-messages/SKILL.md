---
name: writing-git-commit-messages
description: >-
  Draft a commit message from staged, local or branch changes, in Conventional Commits form unless
  the repository uses another convention. Use when asked to write or improve a commit message.
allowed-tools: shell Bash(git *) PowerShell(git *)
---

# Writing Git Commit Messages

Inspect the relevant Git changes using standard Git commands, then draft a conventional commit
message that is specific enough to paste with minimal editing.

## When to Use This Skill

- User asks for a conventional commit message from local or branch changes.

## Step-by-Step Workflows

### Generating a Commit Message

1. Run read-only Git commands in the relevant repository, starting with
   `git status --short --branch`. Disable pagers with `git --no-pager` when reading diffs or logs.
2. Honour the scope the user requested. Otherwise, prefer staged changes:
   - If changes are staged, read `git diff --cached` and draft from those changes only.
   - If nothing is staged but local changes exist, read `git diff` and relevant untracked files.
   - For a branch-wide message, identify the appropriate base from repository or pull-request
     context, then inspect `git diff <base>...HEAD` and `git log <base>..HEAD`. Do not assume the
     base is named `main` or `master`.
3. If there are no changes in the selected scope, explain that there is nothing to generate.
4. Find the repository's commit conventions in its commit-msg hook or commitlint configuration,
   contributor docs and recent `git log` subjects, and follow them with the message rules below. Do
   not invent an issue identifier or infer one solely from an unrelated identifier in the branch
   name.
5. Return the suggested message. Do not stage files or commit unless explicitly asked.

### Applying Message Quality Rules

Follow the [commit message shape](#commit-message-shape), and:

1. Write the subject in the imperative mood, so that it completes "If applied, this commit will
   ...".
2. Write each body bullet that describes a change the same way, with any reason for it as a clause
   ("..., because ..."). Write a bullet that reports evidence - what was tried, including what did
   not work, and what was measured, which the diff cannot show - in the past tense, and a fact that
   stays true in the present. An imperative cannot report a measurement truthfully.
3. Explain rationale and constraints in the body rather than restating the diff.
4. Refer to another commit by what it changed, and to a release by its tag or version number, not by
   commit ID; remove a reference the reader does not need. An ID tells the reader nothing without a
   lookup and is lost when history is rewritten; a commit amended before it was pushed never reaches
   the reader at all. A message Git generates, such as a revert's "This reverts commit ...", keeps
   its ID.

For breaking changes, mixed changes or repositories without issue identifiers, consult
[message examples](references/message-examples.md). The type list and issue-ID scope below are this
skill's fallback preferences, not requirements of Conventional Commits; explicit repository
conventions, including the types a commit-msg hook allows and component scopes, take precedence.

## Commit Message Shape

- Subject: `{type}({ISSUE_ID}): {subject}` for `feat` and `fix` with a known relevant issue;
  otherwise `{type}: {subject}`. The subject starts with a lower-case letter. When its first word is
  a proper name or file name such as `Git` or `README`, put another word first ("fix: read the Git
  config once"), because commitlint's `config-conventional` preset rejects any subject that starts
  with a capital. A message Git generates, such as a merge or a revert, keeps Git's own form.
- Types, when the repository defines none: `feat`, `fix`, `chore`, `refactor`, `test`, `docs`, `ci`,
  `infra`, `spike`.
- Scope: use an issue identifier only when the change is feature- or bug-related.
- Body: blank line after the subject, `-` bullets in sentence case with no full stop at the end,
  72-char wrapping, and concise one-line bullets where possible.
- Trailer: add `Refs:` for `feat` and `fix` when a primary issue is known.

## Troubleshooting

| Issue                     | Solution                                                    |
| ------------------------- | ----------------------------------------------------------- |
| Issue/PR scope is unclear | Use `gh issue view <ISSUE_ID>` or `gh pr view <PR_NUMBER>`. |

## Example

```text
feat(ISSUE-XXXX): add validation for child record updates

- Reject requests that omit the parent reference
- Keep existing state unchanged when validation fails

Refs: [ISSUE-XXXX](https://example.com/issues/ISSUE-XXXX) Add child
validation
```

## References

- [Message examples](references/message-examples.md) - Optional examples for breaking changes, mixed
  intent and scope selection.
- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) - Consult for message
  syntax, breaking-change notation and footer rules. Repository conventions take precedence.
- [Git commit documentation](https://git-scm.com/docs/git-commit) - Consult for Git's commit options
  and message handling; this reference does not authorise creating a commit.
- [How to Write a Git Commit Message](https://cbea.ms/git-commit/) and Git's
  [SubmittingPatches](https://git-scm.com/docs/SubmittingPatches) - the sources of the imperative
  subject and change bullets; consult when a repository's convention is unclear. The lower-case
  subject follows Git and commitlint's `config-conventional` preset.
