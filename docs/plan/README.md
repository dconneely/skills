# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Find why testing-spring-boot loads for production changes

**Type:** debt - **Importance:** low - **Effort:** low

`testing-spring-boot` loads for 7 of 28 requests to change production code, mostly for adding input
validation, which neither tested description prevented (research note 0011, Open questions). Find
what in the description draws those requests, and retest with a held-back set.

## Finish verifying running-agent-clis' facts

**Type:** debt - **Importance:** low - **Effort:** low

The agy facts that need `--dangerously-skip-permissions` were re-run on agy 1.5.32 on 2026-12-16.
Re-run the few facts still tagged "version not recorded" where a current version can show them. Add
a Codex reference once `codex` is installed and its `codex exec` flags, so far known only from
third-party skills, have been run here (research note 0005, Open questions).

## Test prepare-for-publication

**Type:** feature - **Importance:** medium - **Effort:** medium

Following `evaluate-agent-instructions`. Plant synthetic leaks in a repository's files, deleted
files, commit messages, author fields, a tag and image metadata, with a private-looking control that
is not a leak, and compare a review with the skill against the owner's usual one-line request. Check
that no report repeats a planted value and that nothing is changed without approval. If the skill
finds no more, cut the disclosure review to what the runs missed.

## Test authoring-skills

**Type:** feature - **Importance:** low - **Effort:** medium

Following `evaluate-agent-instructions`. For reviews, plant known faults in copies of a good skill
(a name mismatch, a misplaced script, an unmarked vendored reference, a fake secret, an automatic
push step) and measure which it reports, which it misses and whether it edits anything before
approval. For creation, ask it to scaffold three skills of different shapes (instructions only, with
a script, with vendored references) and check the results pass its own review without fixes, with no
empty or unjustified folders.

## Test collaborating-with-other-agents

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluate-agent-instructions`. Run one review over each transport, a Herdr pane and a
fresh CLI run per turn, on a change with planted faults and one wrong review finding, and check that
the reviewer stays read-only, completion is detected without matching reply text, the wrong finding
gets a reasoned rejection, and a fourth round goes to the owner. Run one delegated task too,
checking that the delegate stays in its workspace and the lead verifies its diff.
