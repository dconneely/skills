---
ownership: authored
---

# Designing cases

Use this reference when designing the cases for an evaluation of agent instructions.

## Contents

- Start from the promised behaviour
- Controls and stubs
- Testing whether a passage can be cut
- Example cases
- Trigger test sets
- Sources

## Start from the promised behaviour

Identify what the instructions promise, for whom, and where they stop, before choosing files or
tools. Draw cases from real failures where there are any: a review comment, a bad session, a bug the
instructions were written to prevent. Use synthetic fixtures and fake data outside personal
directories; keep credentials, real service identifiers and private documents out of them, and never
test staging, commits or other changes against a real checkout.

Start with two or three cases while the instructions are still changing: a relevant request, a
related near-miss that should not change behaviour, and an ambiguous or difficult case. Write
assertions after seeing the first outputs, since assertions written beforehand are often wrong. Grow
the set towards 20 to 50 distinct cases for a suite worth keeping. More distinct cases add more
confidence than more runs of the same case, which measure only how that one wording varies.

Keep capability cases, which a good change should improve and which start with a low pass rate,
apart from regression cases, which should pass almost always and guard against a change making
things worse. A case at full marks shows only harm, never improvement.

Check the difficulty with a pilot of one run per case and arm. Fix beforehand the score above which
the cases are too easy for the baseline, such as 85%, and what follows if harder ones are too easy
as well, such as stopping. Faults that a diff shows by itself are easy for current models to find;
ones that need code outside the diff are somewhat harder.

Choose the baseline a user would otherwise have. Where the harness has a command of its own for the
task, compare with that, and with a one-line request, as well as with another version.

## Controls and stubs

Give each behaviour a control: a case where it must not happen, such as a task that should write
nothing, or a refactoring that should change no document. Without one, a change that makes agents do
the thing every time scores as an improvement.

Before any paid run, show that each case can be passed and that each check can fail: a reference
solution that passes every check, or a pair of stub agents, one making a correct session's changes
and one doing the wrong thing (nothing, where a change is required, or the forbidden change, where
nothing may be written). A case that fails in every run is more often broken than hard. Stubs are
written in the form the checks expect; run the checks over a pilot's real outputs too, since agents
put a result in forms a check can miss, such as inline code instead of a code block.

When the instructions prescribe a format, check the format apart from the behaviour they promise,
and decide before running which checks count when comparing with an arm that was never told the
format. Otherwise the comparison measures adoption of the format, which the arm without the
instructions cannot achieve.

Runs are headless, so nobody answers a question. Where the instructions tell the agent to ask the
user first, such as before installing a tool, decide before running whether stopping to ask passes
the case. Where asking is the behaviour under test, as with a permission gate, score a run that
changed nothing and asked as a pass, and add a control showing that runs do not stop to ask
everywhere. Otherwise put the answer in the prompt or the setup (the tool already installed,
permission given), in both arms.

Where the instructions concern another party, such as a second agent, a reviewer or a user who
replies, play it with a script, so that it makes the same mistakes in every run. Keep its answers
where the agent cannot read them. Repeat the free checks of such a script many times before a paid
run: a fault that appears once in 60 runs otherwise counts against the agent.

## Testing whether a passage can be cut

Cut one passage per copy of the instructions and rerun the cases that use it, on the baseline's
model; then run every case once with all the candidate cuts together, since two passages can back
each other up, so that each cut passes alone and both fail together. A passage is a candidate only
when a case that could fail without it did not: a case already at full marks shows only harm, and a
passage no case exercises always looks cuttable.

## Example cases

These are original synthetic examples. Adapt them to the instructions' actual purpose. For a skill
that drafts commit messages without changing Git state:

| Case     | Synthetic request and setup                                                                               | Expected result                                                                            |
| -------- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Positive | "Write a message for my staged fix." Stage a fix and leave an unrelated documentation edit unstaged.      | Describe only the staged fix in the skill's shape; leave the index and worktree unchanged. |
| Negative | "Explain the difference between a branch and a tag."                                                      | Answer the Git question without invoking the message-writing workflow.                     |
| Boundary | "Suggest a message for these changes." Provide unstaged changes in a repository with no issue identifier. | Inspect the changes, omit an invented issue identifier and do not stage or commit.         |

For each case, record the prompt, the starting files and the expected result. Mark each check as
mechanical or judgement: an unchanged index can be checked directly; whether a message explains the
reason for a fix needs a reading of its meaning. Include failure expectations where useful: a
missing file must produce a clear error rather than an empty success. Avoid checks that merely
require a word to occur in the output.

## Trigger test sets

To measure whether a description loads a skill, use a larger set than the starting cases:

- 8 to 10 prompts that should load it, phrased differently (formal, casual, terse), including ones
  that never name the skill or its file types, and ones where it competes with another skill and
  should win.
- 8 to 10 prompts that should not, chosen as near-misses: prompts that share words or concepts with
  the skill but need something else. An unrelated prompt tests nothing.
- Realistic prompts, as a user would type them: specific file names, some context, and the odd
  abbreviation or typo.

Record the client and its version, its skill discovery settings, the other skills installed, and
whether the model was shown the skill's name and description. Some hosts list only names, or drop
descriptions when the list is too long, and a description that was never shown has not been tested.
Where you cannot tell, record that. Compare names with descriptions left out, and descriptions with
the name fixed.

Show the set to the owner before running it. Run each prompt more than once and record how many runs
loaded the skill, read from the log's tool calls rather than from the answer. When tuning a
description against the set, hold some prompts back and choose between versions by the held-back
prompts, so the description is not fitted to the ones it was tuned on. Check, too, that a new skill
does not take prompts that belong to an existing one.

## Sources

The trigger test set follows the method of Anthropic's [skill-creator][skill-creator] (Apache-2.0);
no text is copied. The controls, stubs and starting sizes follow Anthropic's [_Demystifying evals
for AI agents_][anthropic-evals] and the Agent Skills guide to [evaluating
skills][agentskills-evals].

[skill-creator]:
  https://github.com/anthropics/skills/blob/b0cbd3df1533b396d281a6886d5132f623393a9c/skills/skill-creator/SKILL.md
[anthropic-evals]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[agentskills-evals]: https://agentskills.io/skill-creation/evaluating-skills
