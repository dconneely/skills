# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Test and check the repository

**Type:** debt - **Importance:** high - **Effort:** medium

The test suites run by hand but nothing runs them automatically. Add a test runner, a check that the
installed skills keep their scripts executable and their licences, the `.pre-commit-config.yaml`
hooks (the owner's shared hooks, pinned, and the per-skill test hooks) and CI on Ubuntu, macOS and
Windows.

## Publish the repository

**Type:** feature - **Importance:** medium - **Effort:** low

The owner chose to make the repository public once its files and its whole history pass
`check-pii-files` and `check-pii-history`. Blocked on everything else above being committed, so that
what is published is complete.
