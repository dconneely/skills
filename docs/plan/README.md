# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Test when reviewing-for-disclosure loads

**Type:** debt - **Importance:** medium - **Effort:** low

Its review and its verdict have been tested (research note 0020), but not when its description
loads. Run a trigger test, with requests that belong to `securing-github-actions` and to a review of
code for vulnerabilities among those that must not load it.

## Test what push does

**Type:** debt - **Importance:** medium - **Effort:** low

`push` has not been run by an agent. Test, against local remotes, that it takes the right commits,
stops and warns when they hold private data, pushes without asking again once the user says to go
on, keeps tags back, and asks before a force-push. The stop and the override have the same wording
in `publish-to-github`, which has not been tested either.

## Add a commit skill

**Type:** feature - **Importance:** medium - **Effort:** low

An explicit-only `commit` that chooses the changes, splits unrelated ones, takes each message from
`writing-commit-messages`, commits, and handles a failed hook without skipping it. It never pushes.
Asked to "go ahead and commit this", Claude Code loaded the message skill in 1 of 3 runs (research
note 0006); this names it directly. Settle whether it keeps the `Co-Authored-By` line that Claude
Code adds to some messages (research note 0019).

## Finish re-checking running-agent-clis' facts

**Type:** debt - **Importance:** low - **Effort:** low

Most facts were rerun on agy 1.6.4 and Claude Code 2.1.358 on 2026-12-29. Those still tagged agy 1.5
need a person at the terminal (approval prompts, restarts, edits to the settings file), an MCP
server or a quota failure, or were outside that batch. Rerun them when a session allows, and replace
or delete what no longer holds. Add a Codex reference once `codex` is installed and its `codex exec`
flags, so far known only from third-party skills, have been run here (research note 0005, Open
questions).

## Test a shorter writing-documentation

**Type:** debt - **Importance:** low - **Effort:** medium

Compare a version without most of "Write the Useful Information" with the current skill, on the
cases that motivated the text as well as ordinary ones (research notes 0008 and 0013). Test every
rule that is cut: a shorter `writing-commit-messages` failed on two of its cut rules (research note
0019).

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
