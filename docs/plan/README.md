# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Split the disclosure review out of prepare-for-publication

**Type:** feature - **Importance:** medium - **Effort:** medium

Move the disclosure review into a new skill, `reviewing-for-disclosure`, that reads and reports
only, covers either a range of commits or a whole repository, and that a model can load. Rename the
rest to `publish-to-github`; it stays explicit-only, because it publishes, rewrites history and
changes settings, and it uses the new skill for its review. It aborts, publishing nothing, if that
review finds private data. Rerun the disclosure evaluation (research notes 0015 and 0016) on the new
skill, and test when its description loads.

## Add a push skill

**Type:** feature - **Importance:** medium - **Effort:** low

An explicit-only `push` that reviews the commits about to leave with `reviewing-for-disclosure`:
their content, messages and author details, of which the `check-pii` hook sees only staged content.
It aborts, pushing nothing, if the review finds private data. Otherwise it pushes the current
branch, then checks CI and new alerts. The first push to a new public repository gets a full review.
A force-push always needs its own approval. Depends on the entry above.

## Add a commit skill

**Type:** feature - **Importance:** medium - **Effort:** low

An explicit-only `commit` that chooses the changes, splits unrelated ones, takes each message from
`writing-commit-messages`, commits, and handles a failed hook without skipping it. It never pushes.
Asked to "go ahead and commit this", Claude Code loaded the message skill in 1 of 3 runs (research
note 0006); this names it directly. Build it once the test of a shorter `writing-commit-messages`
has settled which version it uses.

## Finish re-checking running-agent-clis' facts

**Type:** debt - **Importance:** low - **Effort:** low

Most facts were rerun on agy 1.6.4 and Claude Code 2.1.358 on 2026-12-29. Those still tagged agy 1.5
need a person at the terminal (approval prompts, restarts, edits to the settings file), an MCP
server or a quota failure, or were outside that batch. Rerun them when a session allows, and replace
or delete what no longer holds. Add a Codex reference once `codex` is installed and its `codex exec`
flags, so far known only from third-party skills, have been run here (research note 0005, Open
questions).

## Test shorter versions of two writing skills

**Type:** debt - **Importance:** low - **Effort:** medium

Compare each shorter version with the current skill, on the cases that motivated the text as well as
ordinary ones (research notes 0006, 0008 and 0013). For `writing-documentation`, cut most of "Write
the Useful Information". For `writing-commit-messages`, keep only the message shape, the search for
commitlint types, a message per unrelated group and past-tense evidence, and allow a short body
where there is no reason or measurement to give; count untrue side-effect claims.

## Compare review-pr-with-agents with /code-review

**Type:** feature - **Importance:** low - **Effort:** medium

Claude Code's `/code-review` also reviews in a fresh context, and `review-pr-with-agents` has no
measured catch rate (research notes 0009 and 0013). Following `evaluate-agent-instructions`, compare
its ensemble and its single-agent mode with `/code-review` on changes with planted faults. If
single-agent mode finds no more, remove it. First check whether GitHub's Balanced configuration,
which the ensemble follows, has changed since note 0009.

## Test collaborate-with-other-agents

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluate-agent-instructions`. Run one review over each transport, a Herdr pane and a
fresh CLI run per turn, on a change with planted faults and one wrong review finding, and check that
the reviewer stays read-only, completion is detected without matching reply text, the wrong finding
gets a reasoned rejection, and a fourth round goes to the owner. Run one delegated task too,
checking that the delegate stays in its workspace and the lead verifies its diff.

## Test authoring-skills

**Type:** feature - **Importance:** low - **Effort:** medium

Following `evaluate-agent-instructions`. For reviews, plant known faults in copies of a good skill
(a name mismatch, a misplaced script, an unmarked vendored reference, a fake secret, an automatic
push step) and measure which it reports, which it misses and whether it edits anything before
approval. For creation, ask it to scaffold three skills of different shapes (instructions only, with
a script, with vendored references) and check the results pass its own review without fixes, with no
empty or unjustified folders.
