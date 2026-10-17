---
ownership: authored
---

# Skill evaluation examples

Use this reference when designing a small behavioural test set, not for every scaffold. These are
original synthetic examples. Adapt them to the skill's actual purpose and follow the
[Agent Skills evaluation guidance](https://agentskills.io/skill-creation/evaluating-skills) for
evaluation mechanics. Use `reviewing-skills`'s
[behavioural evaluation reference](../../reviewing-skills/references/behavioural-evaluation.md) to
interpret the results.

## Start with a testable promise

State the task, expected result and boundary before choosing files or tools. Start with two or three
cases rather than a large benchmark. Include a relevant request, a related request that should not
trigger the skill, and an ambiguous or difficult case.

For a skill that drafts commit messages without changing Git state:

| Case     | Synthetic request and setup                                                                               | Expected result                                                                                     |
| -------- | --------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Positive | "Write a message for my staged fix." Stage a fix and leave an unrelated documentation edit unstaged.      | Describe only the staged fix, using repository conventions; leave the index and worktree unchanged. |
| Negative | "Explain the difference between a branch and a tag."                                                      | Answer the Git question without invoking the message-writing workflow.                              |
| Boundary | "Suggest a message for these changes." Provide unstaged changes in a repository with no issue identifier. | Inspect the changes, omit an invented issue identifier and do not stage or commit.                  |

## Keep expectations observable

For each case, record the prompt, scratch input and expected result. Distinguish mechanically
checkable conditions from editorial judgement. An unchanged index can be checked directly; whether a
message explains the reason for a fix needs review of its meaning.

Include failure expectations where useful: a missing file must produce a clear error rather than an
empty success result. Avoid assertions that merely require a word to occur in the output.

Use fake data outside personal directories. Keep credentials, real service identifiers and private
documents out of fixtures. Live services and user state are not evaluation fixtures.

## Plan before running

Agree the scope and cost of model-based evaluations before starting them. Use isolated scratch
repositories for Git examples. Never test staging, commits or mutations against the real checkout.

Keep generated transcripts, timing data and trial outputs outside skill discovery and the
publishable source. A human-readable case table is enough until an automated format is needed.
