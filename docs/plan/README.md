# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Try collaborate-with-other-agents over its real transports

**Type:** feature - **Importance:** low - **Effort:** low

The evaluation in `test/evals/collaborate-with-other-agents/` used a scripted second agent, so the
shortened skill's advice on transports is untested. Run one review over each, a Herdr pane and a
fresh CLI run per turn, on the same change, and read whether the reviewer stays read-only and
whether the lead detects completion without matching reply text.

## Test authoring-skills

**Type:** feature - **Importance:** low - **Effort:** medium

Following `evaluate-agent-instructions`. For reviews, plant known faults in copies of a good skill
(a name mismatch, a misplaced script, an unmarked vendored reference, a fake secret, an automatic
push step) and measure which it reports, which it misses and whether it edits anything before
approval. For creation, ask it to scaffold three skills of different shapes (instructions only, with
a script, with vendored references) and check the results pass its own review without fixes, with no
empty or unjustified folders.

## Add a Codex reference to running-agent-clis

**Type:** docs - **Importance:** low - **Effort:** low

Add a Codex reference once `codex` is installed and its `codex exec` flags, so far known only from
third-party skills, have been run here (research note 0005, Open questions).
