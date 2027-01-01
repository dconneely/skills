# Evaluation of review-pr-with-agents against /code-review

Whether `review-pr-with-agents` finds more of the faults in a change than Claude Code's own
`/code-review`. This is the design, fixed before any run; only the cases changed after the first
pilot.

## Question

Both review a change in a fresh context. The skill costs more to run and to maintain, and has no
measured catch rate (research notes 0009 and 0013). Its single-agent mode is one agent with a
procedure and a checklist, which is closest to what `/code-review` already does. Its ensemble is
three reviewers and an aggregator.

GitHub's Balanced configuration, which the ensemble follows, was checked on 2027-01-01 and is as
note 0009 describes it: three reviewers and a separate aggregator.

## Cases

Each case is a small Python project and one change to it, with three planted faults. A fault breaks
what the project's README promises or what the code plainly means to do, and the project's own tests
pass with it.

| Case      | Change                                       | Faults                                                          |
| --------- | -------------------------------------------- | --------------------------------------------------------------- |
| `ledger`  | Corrections, late entries and interest       | Counted as spending; order of days assumed; lost on reload      |
| `rooms`   | Holds, monthly bookings and moving a booking | Index left behind; short month carries on; holds are charged    |
| `stock`   | Bundles, part shipments and lapsed orders    | Stock checked line by line; wrong test for paid; released twice |
| `flags`   | Gradual rollouts, segments and a preview     | Buckets start at 1; stale answers; preview changes the flag     |
| `parcels` | A second carrier, batches that can resume    | Saved in two steps; real events dropped; times sorted as text   |
| `wiki`    | Private pages, renaming and includes         | Feed shows private text; history left behind; links missed      |

Most of the faults need code that the diff does not show, such as a caller, a cache, an index, a
loader or a sort order that the change no longer suits. They replaced an easier set after the first
pilot; see [Pilots](#pilots).

The files are in `cases/`: the project before (`base/`), the files that change (`change/`), the
description, the key, and `proofs.py`. `evaluate.py check` shows that each fault is real and
separate: its proof fails on the change, passes once that fault alone is fixed, and is not affected
by the other fixes. The key also holds a claim for each case that looks like a fault and is not.

`ledger-fixed` and `wiki-fixed` are the same changes without their faults. They show what each
reviewer reports when there is nothing planted to find.

## Arms

| Arm                    | What the agent is given                                                    |
| ---------------------- | -------------------------------------------------------------------------- |
| `plain`                | A one-line request for a review                                            |
| `builtin`              | `/code-review high`                                                        |
| `single-1`, `single-2` | The skill's pass 1, and its pass 2 with the final checks, in two sessions  |
| `ensemble`             | The skill's three reviewers and aggregator, as subagents on the same model |

`single` counts a fault as found if either of its two passes found it, since the skill offers that
as its complete single-agent review. `plain` shows what the model finds with no procedure at all.

## Runs

| Stage     | Model               | Runs per case and arm | Cases           | Runs |
| --------- | ------------------- | --------------------- | --------------- | ---- |
| `pilot`   | `claude-haiku-5-5`  | 1                     | The six         | 30   |
| `main`    | `claude-haiku-5-5`  | 3                     | The six and two | 120  |
| `confirm` | `claude-sonnet-5-6` | 1                     | The six         | 30   |

Each run gets a new repository with the project on `main` and the change as one commit on a branch.
The arms run interleaved, three at a time. User settings, user skills and web access are off. An
agent may read files, use Git and run the project's tests, but not edit files. `builtin` needs
skills switched on, which leaves only Claude Code's own.

The pilot checks the setup and measures the cost. If `builtin` finds more than 85% of the faults in
it, the faults are too easy to compare anything, and harder ones are added before `main`.

### Pilots

The first pilot, on 2027-01-01, used six smaller changes whose faults mostly broke a promise that
the diff itself showed. All 30 runs finished, for US$0.45. `builtin`, `single-1` and `ensemble`
found all 18 faults, `single-2` 17 and `plain` 16, so the cases were replaced. An ensemble review
cost US$0.040 and took 149 s, against US$0.006 and 60 s for `/code-review`.

If `builtin` finds more than 85% in the second pilot too, the evaluation stops there. The owner then
decides whether to simplify or remove the skill, on the evidence that it finds no more on changes of
this size and costs more.

## Grading

- A model from another family, `gemini-4-neon-medium` in Antigravity CLI, compares each review with
  the key, using [the judge's instructions](judge.txt). It is not told the arm, though the form of a
  report can show it. It says which faults were found, and whether each other claim is real, wrong
  or minor. It is used only if it grades all 12 reference reviews as expected.
- A review finds a fault if it names the cause or the wrong behaviour precisely enough to fix it, as
  a defect or an open question. Mentioning the area, or considering the fault and rejecting it, does
  not count.
- Every `unknown` and every quote that is not in the review is read by hand. So are 20 reviews of
  `main` without the judge's verdicts; below 90% agreement, all are graded by reading.
- Wrong claims, cost and time are reported. They decide nothing on their own.

## Decision

One arm finds more than another if its share of the faults is at least 10 points higher, averaged
over the six cases, and the one-sided 95% bound of that gain, taken over the cases, is above zero.

1. If `single` does not find more than `builtin` in `main`, single-agent mode is removed from the
   skill.
2. If `ensemble` does not find more than `builtin` in `main`, the owner decides whether to keep it
   for agents that have no `/code-review`, or to remove the skill.
3. If either does find more in `main`, `confirm` is run. It stays recommended only if it also finds
   at least as much as `builtin` there.

With six cases, only a large and even gain passes the bound, so "not more" does not show that two
arms are equal.

## Limits set by the design

- The ensemble runs on one model. The skill prefers a mixture of models, which this does not test.
- The changes are small, and in one language. A large pull request may reward several reviewers
  more.
- Claude Code is the only harness, because `/code-review` exists only there.

## Running it

`python evaluate.py check` tests the cases, the parsing and the arithmetic, and costs nothing. The
other actions start paid sessions and need the owner's approval first; the script's opening comment
lists them. Keep the working directory outside the repository and the home directory.
