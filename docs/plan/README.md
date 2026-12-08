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

## Tune writing-documentation's description

**Type:** feature - **Importance:** medium - **Effort:** low

Research note 0008 found that Claude Code with `claude-haiku-5-5` loaded the skill in 2 of 48 runs
of documentation requests, both through formatting-markdown, while OpenCode loaded it in 17 of 23;
given explicitly, the skill kept an author's facts better (37/45 against 27/45). A description
listing document types gained on the tuning set (13/24 against 2/24) but not on held-back requests
(4/16 each), and was not kept. Try a different shape, such as leading with the action ("before
writing or rewording any documentation file") rather than a list, with a fresh set of held-back
requests, since the last set's results are known.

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
`docs/research/0003-what-evaluations-show-for-securing-github-actions.md`, with two real-world
sessions on Gradle repositories. Remaining work: run a trigger-discovery prompt set, since every run
so far loaded the skill explicitly.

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
