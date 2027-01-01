---
name: drafting-release-notes
description: >-
  Draft the release notes of a version from its merged changes. Use when asked for release notes, or
  for a summary of what a release changes for its users. Not for commit messages.
license: MIT
metadata:
  sourceURL: https://example.invalid/example-project/format/blob/4f1c2d3e5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d/entry-format.md
  copyright: 2025 Example Project
  modified: Only references/entry-format.md is copied, unchanged
---

# Drafting Release Notes

Tell users what a release changes for them, and what they have to do.

## Steps

1. Find the previous release's tag, and list the changes merged since then. Done when every merged
   change is on the list.
2. Leave out the changes that a user cannot notice, and keep that list for the last step.
3. Write one entry for each remaining change, as in [the entry format](references/entry-format.md),
   which every draft needs. Done when each entry says what a user can now do, or has to do.
4. Show the user the draft and the list of changes that were left out. Publish nothing.

## Pitfalls

- A change that needs action from users, such as a renamed setting, goes first, even if it is small.
- Do not take an entry's text from a commit message, which is written for developers.
