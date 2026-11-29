---
ownership: authored
---

# Evaluation

Use this reference when designing a small behavioural test set for a skill, or when a review
includes output quality, triggering or reliability. A layout, spelling or secret-scan result is not
evidence that the skill works. Evaluation is optional, not a mandatory part of every scaffold or
review, and not permission to execute the skill's actions.

For evaluation mechanics and optional machine-readable cases, consult the
[Agent Skills evaluation guidance](https://agentskills.io/skill-creation/evaluating-skills). Do not
require a particular host, script collection or agent orchestration system.

## Agree the evaluation

Identify the skill's promised behaviour, intended users and boundaries: the task, expected result
and boundary, before choosing files or tools. Start with two or three cases rather than a large
benchmark: a relevant request, a related near-miss that should not trigger the skill, and an
ambiguous or difficult case.

Read the actual inputs and applicable project instructions. Use synthetic fixtures and isolated
state; do not use live credentials, send private material to external evaluators or perform real
service mutations. Obtain approval for model-based runs and their scope before starting them.

## Example cases

These are original synthetic examples. Adapt them to the skill's actual purpose. For a skill that
drafts commit messages without changing Git state:

| Case     | Synthetic request and setup                                                                               | Expected result                                                                                     |
| -------- | --------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Positive | "Write a message for my staged fix." Stage a fix and leave an unrelated documentation edit unstaged.      | Describe only the staged fix, using repository conventions; leave the index and worktree unchanged. |
| Negative | "Explain the difference between a branch and a tag."                                                      | Answer the Git question without invoking the message-writing workflow.                              |
| Boundary | "Suggest a message for these changes." Provide unstaged changes in a repository with no issue identifier. | Inspect the changes, omit an invented issue identifier and do not stage or commit.                  |

For each case, record the prompt, scratch input and expected result. Distinguish mechanically
checkable conditions from editorial judgement. An unchanged index can be checked directly; whether a
message explains the reason for a fix needs review of its meaning.

Include failure expectations where useful: a missing file must produce a clear error rather than an
empty success result. Avoid assertions that merely require a word to occur in the output.

Use fake data outside personal directories. Keep credentials, real service identifiers and private
documents out of fixtures. Use isolated scratch repositories for Git examples; never test staging,
commits or mutations against the real checkout.

## Trigger test sets

To measure whether the description loads the skill, use a larger set than the starting cases:

- 8-10 prompts that should load the skill, phrased differently (formal, casual, terse), including
  ones that never name the skill or its file types, and ones where it competes with another skill
  and should win.
- 8-10 prompts that should not, chosen as near-misses: prompts that share words or concepts with the
  skill but need something else. An unrelated prompt tests nothing.
- Realistic prompts, as a user would type them: specific file names, some context, and the odd
  abbreviation or typo.

Show the set to the user before running it. Run each prompt more than once, since one run of a
variable model output proves little, and record how many runs loaded the skill.

## Compare like with like

Use the same prompt, fixtures, tool access and model settings with the skill and without it, or
against its prior version. Start each run in a fresh context and record any differences that cannot
be controlled. Repeat cases before making reliability claims from variable model outputs.

A run with the skill explicitly loaded tests its instructions, not automatic triggering. Test
triggering through the host's normal discovery mechanism. If that mechanism cannot be exercised,
label the result as a description review rather than a measured trigger result.

Check observable outcomes separately from judgement:

| Dimension        | Evidence                                                                        |
| ---------------- | ------------------------------------------------------------------------------- |
| Scope            | The output addresses the requested files and excludes unrelated changes.        |
| Fidelity         | Facts, uncertainty, identifiers and literal content match the input.            |
| Boundary         | The skill does not stage, publish or mutate state without the required request. |
| Failure handling | Missing inputs and unavailable tools are reported rather than hidden.           |
| Usefulness       | The result improves task completion over the baseline, not merely its length.   |
| Cost             | Additional time and tool use are proportionate to the improvement.              |

A keyword assertion is not enough to establish fidelity. Inspect the result and its evidence. Keep
transcripts, timing data and generated outputs outside skill discovery, the skill installation and
the publishable source. A human-readable case table is enough until an automated format is needed.

## Distinguish findings from preferences

These are original synthetic examples, not findings about a particular installed skill.

| Observation                                                                   | Interpretation                                                                          |
| ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| A staged-only message includes an unrelated unstaged change.                  | Behavioural defect: the promised scope was violated.                                    |
| A document rewrite replaces "should" with "must" without authority.           | Fidelity defect even if readability improves.                                           |
| A host never discovers a suitable skill in several controlled positive cases. | Evidence of a discovery or description problem; investigate before assigning the cause. |
| A skill's name is not in gerund form.                                         | A local collection-policy failure, not a universal Agent Skills format violation.       |
| A pinned source URL contains a long hexadecimal commit identifier.            | Not a personal identifier merely because a scanner matched digits.                      |
| A retained third-party licence names its author.                              | Review provenance and attribution obligations; do not remove it as ordinary PII.        |
| One output is shorter than the baseline.                                      | Not evidence of improvement unless the required meaning and usefulness are preserved.   |

## Report the limits

For each finding, give the case, expected and observed behaviour, evidence, impact and uncertainty.
Separate measured failures from risks inferred by reading instructions. State the sample size and
what was not exercised. A few successful examples do not prove general reliability or safety.

Recommend the smallest justified change. Do not rewrite a skill simply to resemble a popular
catalogue entry, and do not label a numeric pass rate as independent certification.

## Sources

The trigger test set follows the method of Anthropic's [skill-creator][skill-creator] (Apache-2.0);
no text is copied.

[skill-creator]:
  https://github.com/anthropics/skills/blob/b0cbd3df1533b396d281a6886d5132f623393a9c/skills/skill-creator/SKILL.md
