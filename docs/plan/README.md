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

`test/test.sh` runs every suite, but only by hand. Add the `.pre-commit-config.yaml` hooks (the
owner's shared hooks and doc-kit's, pinned, and the per-skill test hooks) and CI on Ubuntu, macOS
and Windows.

## Check spelling with typos instead of CSpell

**Type:** debt - **Importance:** medium - **Effort:** low

Each skill carries a `cspell.json` dictionary that only `review_skill.sh` reads, and only where
CSpell is installed, so the dictionaries mostly go unchecked and are installed with skills that
never read them. `typos` flags known misspellings rather than every unknown word, so it needs almost
no dictionary, and it can flag US spellings, which suits the UK English rule. Run it as a hook here,
with one `_typos.toml` at the root for any exceptions; delete the skills' `cspell.json` files, make
spelling an optional step in `review_skill.sh` that runs `typos` when it is installed, and drop the
"Treat CSpell as a quality gate" rule from `authoring-skills`.

## Publish the repository

**Type:** feature - **Importance:** medium - **Effort:** low

The owner chose to make the repository public once its files and its whole history pass
`check-pii-files` and `check-pii-history`. Blocked on everything else above being committed, so that
what is published is complete.
