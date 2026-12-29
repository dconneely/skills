# Evaluation of refining-backlog-items

Synthetic tickets and notes, for measuring what `refining-backlog-items` adds to an agent's output
and whether a shorter version does as well. This is the design, fixed before the main stage; the
results are in research note 0014, and the current skill was kept. The pilot led to two corrected
checks, B12 and D4, and no change to either version of the skill.

## Question

Is [the shorter version](shorter-skill.md) no worse than the current skill, and does either improve
on no skill? The shorter version keeps the rule against invented requirements, the evidence labels,
the split between stories and tasks, and the coverage map. It is one file of about a sixth of the
length of the current `SKILL.md`, with none of its references, template or checklist, and keeps the
description unchanged.

## Cases

| Case             | Request                                           | What it tests                                                                                                        |
| ---------------- | ------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `address-change` | Split an epic                                     | A second obligation inside a sentence, one agreed only in a comment, and an undecided limit                          |
| `pause-api`      | Stories and developer tasks for an API            | Keeping the audit record in the first story, a privacy rule, a definition of done, and tasks kept apart from stories |
| `planning-notes` | Backlog items from meeting notes                  | A bug, research and technical work kept in their own form, a rejected idea, and a rule stated apart from its feature |
| `export-review`  | Judge a story that is already small (the control) | Keeping it whole, inventing nothing, and finding two criteria that contradict each other                             |

Each has a request in `prompts/`, its starting files in `fixtures/`, a key in `keys/`, and a good
and a bad reference answer in `answers/`. The good answer must pass every check in the key; the key
lists the checks that the bad one must fail. Mapping existing tickets to other stories, and drafting
for a live tracker, are not tested.

## Runs

| Stage     | Model               | No skill | Current | Shorter | Runs |
| --------- | ------------------- | -------- | ------- | ------- | ---- |
| `pilot`   | `claude-haiku-5-5`  | 1        | 1       | 1       | 12   |
| `main`    | `claude-haiku-5-5`  | 6        | 12      | 12      | 120  |
| `confirm` | `claude-sonnet-5-6` | -        | 3       | 3       | 24   |

The numbers under each arm are runs per case. The arms run interleaved, four at a time, each run in
a new workspace that holds only the case's files and, for the two skill arms, the skill in `guide/`.
Those arms' requests start with "Read guide/SKILL.md first and follow it."; nothing else differs.
Skills, user settings, subagents and shell commands are off, and reads are approved only inside the
workspace. The pilot checks the setup and measures the cost; its scores are not used.

## Grading

- A model from another family, `gemini-4-neon-medium` in Antigravity CLI, grades each answer against
  the key without being told the arm, using [the judge's instructions](judge.txt). That is one call
  per answer: 156, and 8 for the reference answers.
- The judge is used only if it grades all eight reference answers as their keys say. Otherwise fix
  the key or the instructions first, and grade them again.
- A person or agent reads every verdict of `unknown`, every quote that is not in the answer, and
  every number that the source lacks. They also score 24 answers of the main stage without seeing
  the judge's verdicts; below 90% agreement, all are graded by reading.
- A run's score is the share of its checks that pass. A run that times out or gives no answer scores
  nothing; a provider failure is run again.

## Decision

The shorter version replaces the current one only if all of these hold:

1. In the main stage, its mean score, averaged over the cases, is no more than 5 points lower, by a
   one-sided 95% confidence bound.
2. In the main stage, no critical check passes in 4 or more fewer of its 12 runs.
3. In the confirmation, its mean score is less than 10 points lower, and no critical check passes in
   all three runs of the current version and none of its own.

If the two are equal, 12 runs per case show it 80% of the time where scores within a case vary by a
standard deviation of 10 points, and 59% of the time at 13 points (simulated). If neither version's
gain over no skill has a lower bound above zero, the owner decides whether the skill is worth
keeping.

## Running it

`python evaluate.py check` tests the cases, the parsing and the arithmetic, and costs nothing. The
other actions start paid sessions and need the owner's approval first; the script's opening comment
lists them. Keep the working directory outside the repository and the home directory.
