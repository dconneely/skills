---
ownership: authored
---

# Behavioural evaluation

Use this reference when the review includes output quality, triggering or reliability. A layout,
spelling or secret-scan result is not evidence that the skill works. This is an optional extension
to the baseline review, not permission to execute the skill's actions.

## Agree the evaluation

Identify the skill's promised behaviour, intended users and boundaries. Select a few realistic
prompts with expected results and at least one boundary case. Include both requests that should
trigger the skill and near-misses that should not.

Read the actual inputs and applicable project instructions. Use synthetic fixtures and isolated
state; do not use live credentials, send private material to external evaluators or perform real
service mutations. Obtain approval for model-based runs and their scope before starting them.

For a small initial set, see
[creating-skills' evaluation examples](../../creating-skills/references/evaluation-examples.md). For
evaluation mechanics and optional machine-readable cases, consult
[Agent Skills evaluation guidance](https://agentskills.io/skill-creation/evaluating-skills). Do not
require a particular host, script collection or agent orchestration system.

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
transcripts and generated outputs outside the skill installation and publishable source.

## Distinguish findings from preferences

These are original synthetic examples, not findings about a particular installed skill.

| Observation                                                                   | Interpretation                                                                          |
| ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| A staged-only message includes an unrelated unstaged change.                  | Behavioural defect: the promised scope was violated.                                    |
| A document rewrite replaces "should" with "must" without authority.           | Fidelity defect even if readability improves.                                           |
| A host never discovers a suitable skill in several controlled positive cases. | Evidence of a discovery or description problem; investigate before assigning the cause. |
| A skill has no `cspell.json`.                                                 | A local collection-policy failure, not a universal Agent Skills format violation.       |
| A pinned source URL contains a long hexadecimal commit identifier.            | Not a personal identifier merely because a scanner matched digits.                      |
| A retained third-party licence names its author.                              | Review provenance and attribution obligations; do not remove it as ordinary PII.        |
| One output is shorter than the baseline.                                      | Not evidence of improvement unless the required meaning and usefulness are preserved.   |

## Report the limits

For each finding, give the case, expected and observed behaviour, evidence, impact and uncertainty.
Separate measured failures from risks inferred by reading instructions. State the sample size and
what was not exercised. A few successful examples do not prove general reliability or safety.

Recommend the smallest justified change. Do not rewrite a skill simply to resemble a popular
catalogue entry, and do not label a numeric pass rate as independent certification.
