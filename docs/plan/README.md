# Plan

Single ranked backlog, most important first. Entries are **deleted** when done, never annotated - a
plan that accumulates completed entries stops being read.

Each entry is a heading, a tag line, then **one paragraph**. No design; anything longer needs an ADR
or a plan note beside this file.

- **Type** - `bug`, `debt`, `feature` or `docs`.
- **Importance** - `low`, `medium`, `high`: what it costs to keep not doing this.
- **Effort** - `low` under a day, `medium` under a week, `high` larger or not yet known.

## Retest refining-backlog-items' description

**Type:** bug - **Importance:** low - **Effort:** low

In Claude Code with `claude-haiku-5-5`, `refining-backlog-items` loads in about 20 of 32 should-load
runs, below the bar of 24. A trial description loaded it in 44 of 48 should-load runs against 29,
with no near-miss loads, but gained only 3 of the 4 held-back loads the rule required, because the
current description already loaded for half the held-back requests (research note 0011). Rerun the
same trial against a new, larger held-back set written before the runs, and adopt it if it passes.

## Build test repositories for securing-by-design

**Type:** feature - **Importance:** medium - **Effort:** high

The skill's structure is checked, but not whether it finds design flaws, avoids inventing controls,
or writes actions that can be carried out. Build four small fixtures with planted flaws and answer
keys (a Spring Boot API, a Helm chart, an agent service, a design document), run the skill and three
baselines on each, and measure recall, invented controls, precision, actionability and cost. Where
the fixtures live and the run budget are the owner's decisions. Working notes:
[`securing-by-design-test-repos.md`](securing-by-design-test-repos.md).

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
empty or unjustified folders.

## Test collaborating-with-other-agents

**Type:** feature - **Importance:** low - **Effort:** low

Following `evaluate-agent-instructions`. Run one review over each transport, a Herdr pane and a
fresh CLI run per turn, on a change with planted faults and one wrong review finding, and check that
the reviewer stays read-only, completion is detected without matching reply text, the wrong finding
gets a reasoned rejection, and a fourth round goes to the owner. Run one delegated task too,
checking that the delegate stays in its workspace and the lead verifies its diff.
