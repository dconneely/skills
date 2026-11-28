# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Adopt doc-kit

**Type:** docs - **Importance:** high - **Effort:** low

The skills, their research notes, their evaluation how-to and the record of where research is kept
came from the owner's dotfiles with their history. Give them doc-kit's structure (v0.13.0): the map,
the core documents, an adoption record and the agent instructions, then migrate what came across.
The migration worksheet is [`adopt-doc-kit.md`](adopt-doc-kit.md). Everything below files into the
structure this creates.

## Licence the authored skills

**Type:** docs - **Importance:** high - **Effort:** low

The owner chose one MIT `LICENCE` at the root, naming the owner, for everything written here, to be
recorded as a decision. Skills written here then carry no licence of their own, so
`refining-backlog-items` loses its `LICENCE` and its "contributors" notices; skills adapted from
others keep theirs, as their sources' terms require. Blocks publishing.

## Install the skills

**Type:** feature - **Importance:** high - **Effort:** low

Until this lands, only the dotfiles install the skills. Add an `install.sh` that links each skill
into `~/.agents/skills/`, and into Claude Code's and Antigravity CLI's folders when they are
installed, backing up anything in the way and pruning links left by removed skills. It comes from
the dotfiles' installer, which loses those steps when the skills leave it. It must run under MSYS2
on Windows.

## Test and check the repository

**Type:** debt - **Importance:** high - **Effort:** medium

The skill tests came across but nothing runs them here yet. Add a test runner, the installed-files
check, the `.pre-commit-config.yaml` hooks (the owner's shared hooks, pinned, and the per-skill test
hooks) and CI on Ubuntu, macOS and Windows.

## Publish the repository

**Type:** feature - **Importance:** medium - **Effort:** low

The owner chose to make the repository public once its files and its whole history pass
`check-pii-files` and `check-pii-history`. Blocked on the licence, and on everything else above
being committed, so that what is published is complete.
