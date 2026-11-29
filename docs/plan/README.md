# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Publish the repository

**Type:** feature - **Importance:** medium - **Effort:** low

The owner chose to make the repository public once its files and its whole history pass
`check-pii-files` and `check-pii-history`. Blocked on everything else above being committed, so that
what is published is complete.

## Build test repositories for securing-by-design

**Type:** feature - **Importance:** medium - **Effort:** high

The skill's structure is checked, but not whether it finds design flaws, avoids inventing controls,
or writes actions that can be carried out. Build four small fixtures with planted flaws and answer
keys (a Spring Boot API, a Helm chart, an agent service, a design document), run the skill and three
baselines on each, and measure recall, invented controls, precision, actionability and cost. Where
the fixtures live and the run budget are the owner's decisions. Working notes:
[`securing-by-design-test-repos.md`](securing-by-design-test-repos.md).

## Test securing-github-actions

**Type:** feature - **Importance:** low - **Effort:** low

Review-mode (7 sanitised `zizmor` v1.32.0 workflows) and isolated edit-mode (`E1`-`E3` x 3 reps on
both `agy` `gemini-3.8-flash-medium` and `claude` `claude-haiku-5-5`, confirming the `verifying.md`
fix) evaluations are recorded in
`docs/research/0003-what-evaluations-show-for-securing-github-actions.md`. Remaining work: record
the two October 2026 runs on Gradle repositories, each a workflow hardening and a follow-up: in
play-eightbit, the Windows `setup-gradle` basic cache provider stopped saving until a follow-up
stopped the Gradle daemon; in play-bazlang, the follow-up moved Dependabot's schedule. Also run a
trigger-discovery prompt set.

## Test writing-ste

**Type:** feature - **Importance:** low - **Effort:** low

Clarity-mode evaluation across the 12 regression cases (24 runs on `claude` `claude-haiku-5-5` and
24 runs on `agy` `gemini-3.8-flash-medium`, plus `scripts/ste_check.py` comparison) is recorded in
`docs/research/0004-what-evaluations-show-for-writing-ste.md`, and the regression fixtures and
grading criteria were moved there out of the installed skill to eliminate the `agy` answer-key leak.
Remaining work: rerun the `agy` skill arm cleanly without the in-skill grading key, and test
automatic triggering and dictionary-backed strict review.

## Test writing-documentation

**Type:** feature - **Importance:** low - **Effort:** low

Following `authoring-skills`' evaluation reference. Check that it picks the right document purpose
(`references/document-purposes.md`) for a handful of requests (a README, a how-to, a design note, a
reference page) and that its edits keep the author's facts. Include near-miss prompts that shouldn't
load it, such as code comments.

## Test formatting-markdown

**Type:** feature - **Importance:** low - **Effort:** low

Following `authoring-skills`' evaluation reference. Mostly mechanical: a set of messy Markdown
files, run with and without the skill, checked with its own Prettier and markdownlint configs
(`assets/`). The behavioural question is whether it leaves vendored files and front matter alone.

## Test writing-git-commit-messages

**Type:** feature - **Importance:** low - **Effort:** low

Following `authoring-skills`' evaluation reference. Give it staged diffs of known kinds (a fix, a
refactor, a multi-part change, one with a history worth recording) and grade the messages against
`references/message-examples.md` and a repository's `AGENTS.md` rules: Conventional Commits first
line, history in the body, no personal details. Check that it never commits or pushes unasked.

## Test authoring-skills

**Type:** feature - **Importance:** low - **Effort:** medium

Following its own evaluation reference. For reviews, plant known faults in copies of a good skill (a
name mismatch, a misplaced script, an unmarked vendored reference, a fake secret, an automatic push
step) and measure which it reports, which it misses and whether it edits anything before approval.
For creation, ask it to scaffold three skills of different shapes (instructions only, with a script,
with vendored references) and check the results pass its own review without fixes, with no empty or
unjustified folders. Check too that requests of both kinds load it.
