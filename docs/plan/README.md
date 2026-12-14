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

## Tune securing-github-actions' description

**Type:** feature - **Importance:** medium - **Effort:** low

Research note 0003 found that Claude Code with `claude-haiku-5-5` loaded the skill in 16 of 40 runs
of workflow requests, and never for adding a job, caching or an OS matrix to an existing workflow,
or for a question about fork pull requests and secrets; OpenCode loaded it in 32 of 40, and neither
for near-misses. Given explicitly, the skill passed 17 of 18 edit runs against 0 of 18 without it.
Try a description that says to load it before any change to a workflow file, however small, and for
questions about what a workflow exposes, then rerun the note's trigger set on both descriptions with
fresh held-back requests, as in research note 0008. The skill now also updates pinned actions: add
requests to update actions or fix their alerts, and Gradle-only update requests as near-misses.

## Tune running-agent-clis' description

**Type:** feature - **Importance:** low - **Effort:** low

Research note 0010 found that Claude Code with `claude-haiku-5-5` loads the skill in 13 of 40 runs
of requests that should load it, and never for a native subagent investigation, starting `claude -p`
in the background, writing permission rules or recording a harness behaviour. Try wording for those
cases, then rerun the note's trigger set with fresh held-back requests, as in research note 0008,
approving reads only inside the workspace.

## Check explicit-only skills in Gemini CLI

**Type:** debt - **Importance:** low - **Effort:** high

When Gemini CLI is available, check how it activates `evaluate-agent-instructions` and
`review-pr-with-agents` without an explicit request. Its
[skill loader](https://github.com/google-gemini/gemini-cli/blob/81ea1a3773fed80923b76216932029b870e5c81b/packages/core/src/skills/skillLoader.ts)
does not retain `disable-model-invocation`; both skill bodies ask the agent to wait for an explicit
invocation. Test the activation and consent behaviour, then decide how to document or enforce the
intended boundary.

## Assess Anthropic skill uploads

**Type:** debt - **Importance:** low - **Effort:** high

If claude.ai uploads or the Skills API become supported targets, assess packaging for
`evaluate-agent-instructions` and `review-pr-with-agents`. Anthropic's
[frontmatter rules](https://code.claude.com/docs/en/skills#using-skill-frontmatter-outside-claude-code)
reject `disable-model-invocation` on those paths, although Claude Code supports it. Decide how to
package the skills and preserve or state the limits of their explicit-only behaviour.

## Finish verifying running-agent-clis' facts

**Type:** debt - **Importance:** low - **Effort:** low

The December 2026 pass re-ran its `claude`, `agy` and `opencode` facts on the installed versions,
except those that need `agy --dangerously-skip-permissions`: the session's auto-mode classifier
refused a run combining it with a sandbox turned off. Re-run those (file reads under the flag, an
allow list ending the session, the settings-file behaviour) where the owner approves the flag, and
the few facts still tagged "version not recorded". Add a Codex reference once `codex` is installed
and its `codex exec` flags, so far known only from third-party skills, have been run here (research
note 0005, Open questions).

## Test authoring-skills

**Type:** feature - **Importance:** low - **Effort:** medium

Following `evaluate-agent-instructions`. For reviews, plant known faults in copies of a good skill
(a name mismatch, a misplaced script, an unmarked vendored reference, a fake secret, an automatic
push step) and measure which it reports, which it misses and whether it edits anything before
approval. For creation, ask it to scaffold three skills of different shapes (instructions only, with
a script, with vendored references) and check the results pass its own review without fixes, with no
empty or unjustified folders. Check too that requests of both kinds load it.

## Test collaborating-with-other-agents

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluate-agent-instructions`. Run one review over each transport, a Herdr pane and a
fresh CLI run per turn, on a change with planted faults and one wrong review finding, and check that
the reviewer stays read-only, completion is detected without matching reply text, the wrong finding
gets a reasoned rejection, and a fourth round goes to the owner. Run one delegated task too,
checking that the delegate stays in its workspace and the lead verifies its diff. Include near-miss
prompts, such as a request for a built-in subagent, that should not load it.
