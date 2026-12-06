# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Build test repositories for securing-by-design

**Type:** feature - **Importance:** medium - **Effort:** high

The skill's structure is checked, but not whether it finds design flaws, avoids inventing controls,
or writes actions that can be carried out. Build four small fixtures with planted flaws and answer
keys (a Spring Boot API, a Helm chart, an agent service, a design document), run the skill and three
baselines on each, and measure recall, invented controls, precision, actionability and cost. Where
the fixtures live and the run budget are the owner's decisions. Working notes:
[`securing-by-design-test-repos.md`](securing-by-design-test-repos.md).

## Finish verifying running-agent-clis' facts

**Type:** debt - **Importance:** low - **Effort:** low

The December 2026 pass re-ran its `claude`, `agy` and `opencode` facts on the installed versions,
except those that need `agy --dangerously-skip-permissions`: the session's auto-mode classifier
refused a run combining it with a sandbox turned off. Re-run those (file reads under the flag, an
allow list ending the session, the settings-file behaviour) where the owner approves the flag, and
the few facts still tagged "version not recorded". Add a Codex reference once `codex` is installed
and its `codex exec` flags, so far known only from third-party skills, have been run here (research
note 0005, Open questions).

## Test securing-github-actions

**Type:** feature - **Importance:** low - **Effort:** low

Review-mode (7 sanitised `zizmor` v1.32.0 workflows) and isolated edit-mode (`E1`-`E3` x 3 reps on
both `agy` `gemini-3.8-flash-medium` and `claude` `claude-haiku-5-5`, confirming the `verifying.md`
fix) evaluations are recorded in
`docs/research/0003-what-evaluations-show-for-securing-github-actions.md`. Remaining work: record
the two October 2026 runs on Gradle repositories: in play-eightbit, a workflow hardening, then a
follow-up that stopped the Gradle daemon so the Windows `setup-gradle` basic cache would save; in
play-bazlang, a workflow hardening, then a follow-up that set Dependabot's schedule to 20:00
Europe/London. Also run a trigger-discovery prompt set.

## Test writing-documentation

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluating-agent-instructions`. Check that it picks the right document purpose
(`references/document-purposes.md`) for a handful of requests (a README, a how-to, a design note, a
reference page) and that its edits keep the author's facts. Include near-miss prompts that shouldn't
load it, such as code comments.

## Test formatting-markdown

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluating-agent-instructions`. Mostly mechanical: a set of messy Markdown files, run
with and without the skill, checked with its own Prettier and markdownlint configs (`assets/`). The
behavioural question is whether it leaves vendored files and front matter alone.

## Test writing-git-commit-messages

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluating-agent-instructions`. Give it staged diffs of known kinds (a fix, a refactor, a
multi-part change, one with a history worth recording) and grade the messages against its content
rules and a repository's `AGENTS.md` rules: Conventional Commits first line, history in the body, no
personal details. Check that it never commits or pushes unasked, and that a request to commit loads
it as well as a request for a message.

## Test authoring-skills

**Type:** feature - **Importance:** low - **Effort:** medium

Following `evaluating-agent-instructions`. For reviews, plant known faults in copies of a good skill
(a name mismatch, a misplaced script, an unmarked vendored reference, a fake secret, an automatic
push step) and measure which it reports, which it misses and whether it edits anything before
approval. For creation, ask it to scaffold three skills of different shapes (instructions only, with
a script, with vendored references) and check the results pass its own review without fixes, with no
empty or unjustified folders. Check too that requests of both kinds load it.

## Test collaborating-with-other-agents

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluating-agent-instructions`. Run one review over each transport, a Herdr pane and a
fresh CLI run per turn, on a change with planted faults and one wrong review finding, and check that
the reviewer stays read-only, completion is detected without matching reply text, the wrong finding
gets a reasoned rejection, and a fourth round goes to the owner. Run one delegated task too,
checking that the delegate stays in its workspace and the lead verifies its diff. Include near-miss
prompts, such as a request for a built-in subagent, that should not load it.

## Test evaluating-agent-instructions

**Type:** feature - **Importance:** low - **Effort:** medium

Following its own method. Ask it to plan the evaluation of another skill, such as
`writing-git-commit-messages`, and check that it asks for approval before any run, gives each case a
control and a stub pair, fixes the sample size and test before running, and keeps answer keys out of
reach of the runs. Then give it saved results with a planted leak and a gap too small to be
significant, and check that it excludes the leaked run and reports no measured difference.

## Write a runner script for agent CLIs

**Type:** feature - **Importance:** low - **Effort:** medium

Worth doing once `collaborating-with-other-agents` and `evaluating-agent-instructions` have each
started agents through `running-agent-clis` and shown what they share. A cross-platform Python
script in `running-agent-clis/scripts/` that runs one CLI non-interactively from a prompt file, with
stdin closed, a time limit that stops the process tree, an opaque workspace if asked, and the log,
diff and metadata saved (research note 0005).
