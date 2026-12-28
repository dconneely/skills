# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Make collaborating-with-other-agents explicit-only

**Type:** feature - **Importance:** medium - **Effort:** low

It can start other agents, which cost money, so it should load only when invoked, as
`collaborate-with-other-agents`. `review-pr-with-agents` tells the agent to use it for external
reviewers, which an agent cannot be relied on to do with an explicit-only skill (research note
0013), so first give `review-pr-with-agents` the rules it needs from it, and have
`running-agent-clis` tell the user to invoke it instead. This is a breaking change for anyone who
installed the skill. Done when no skill tells the agent to load it, no file outside the changelog
and the research notes uses the old name, and a session loads it when invoked.

## Stop linking skills twice for Antigravity CLI

**Type:** debt - **Importance:** low - **Effort:** low

Google documents that Antigravity reads `~/.agents/skills/`, so the installer's second link in
`~/.gemini/antigravity-cli/skills/` looks redundant (research note 0013). With only the shared link,
check on the installed `agy` that a skill is discovered, loads through `/<skill-name>` and can read
its references. If so, stop creating the second link, have `install.sh` remove the ones it made, and
update the specification.

## Test running-agent-clis' shorter description

**Type:** debt - **Importance:** medium - **Effort:** low

Its description lost the clause on native subagents after the last trigger test, so the one in use
is untested (research note 0010). With the owner's approval of the cost, rerun that note's
should-load and near-miss requests, without the three on subagents, against the previous wording.
Restore the wording if the shorter one loads clearly less often; otherwise record the result.

## Test refining-backlog-items' output

**Type:** debt - **Importance:** medium - **Effort:** medium

Only its triggering has been tested, and much of its long `SKILL.md` explains INVEST and Scrum,
which a model may already know (research note 0013). Following `evaluate-agent-instructions`,
compare it with no skill, and with a version cut to the rule against invented requirements, the
evidence labels, the split between stories and tasks, and the coverage map. Include a source ticket
whose second obligation is easy to miss. Keep the shorter version if it does no worse.

## Merge formatting-markdown into writing-documentation

**Type:** debt - **Importance:** medium - **Effort:** medium

`formatting-markdown` improved nothing measured beyond its fallback format and its rule against
unapproved downloads (research notes 0007 and 0013). Cut it to those and the order of the hooks, and
move that into `writing-documentation` as a reference with its two configuration files. Done when a
trigger test, with the owner's approval of its cost, shows the merged description loading for
formatting requests about as often as `formatting-markdown` does now, and every other mention of the
old name is updated. If it loads clearly less often, keep the trimmed skill separate instead.

## Test prepare-for-publication

**Type:** feature - **Importance:** medium - **Effort:** medium

Following `evaluate-agent-instructions`. Plant synthetic leaks in a repository's files, deleted
files, commit messages, author fields, a tag and image metadata, with a private-looking control that
is not a leak, and compare a review with the skill against the owner's usual one-line request. Check
that no report repeats a planted value and that nothing is changed without approval. If the skill
finds no more, cut the disclosure review to what the runs missed.

## Find why testing-spring-boot loads for production changes

**Type:** debt - **Importance:** low - **Effort:** low

`testing-spring-boot` loads for 7 of 28 requests to change production code, mostly for adding input
validation, which neither tested description prevented (research note 0011, Open questions). Find
what in the description draws those requests, and retest with a held-back set.

## Finish verifying running-agent-clis' facts

**Type:** debt - **Importance:** low - **Effort:** low

The newest facts are from agy 1.5.32 and Claude Code 2.1.346, while agy 1.6.4 and Claude Code
2.1.358 were installed on 2026-12-28. Re-run the facts that later work relies on, and the few still
tagged "version not recorded", where a current version can show them. Add a Codex reference once
`codex` is installed and its `codex exec` flags, so far known only from third-party skills, have
been run here (research note 0005, Open questions).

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

## Test collaborating-with-other-agents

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

## Protect release tags

**Type:** feature - **Importance:** low - **Effort:** low

Only once the owner decides to publish releases: nothing stops a `v*` tag from being moved or
deleted, so a user who pins one could receive different content. Add a GitHub tag ruleset for `v*`
that blocks updates and deletion, with the owner's approval of the change, and confirm it with
`prepare-for-publication`'s settings comparison.
