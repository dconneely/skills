# Evaluation of review-pr-with-agents against /code-review

Whether `review-pr-with-agents` finds more of the faults in a change than Claude Code's own
`/code-review`. This is the design, fixed before any run.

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

| Case       | Change                                         | Faults                                                     |
| ---------- | ---------------------------------------------- | ---------------------------------------------------------- |
| `lending`  | Renewals, free days and a limit on fees        | Units changed for a caller outside the diff; rule; limit   |
| `feedsync` | Retries, and carrying on after an interruption | Wrong errors retried; state saved too early; 0 ignored     |
| `search`   | Search in one language, with answers kept      | Cache key; a caller changes the kept list; stale answers   |
| `depot`    | Folders, a viewer role and a read-only switch  | Path check; a role that one check misses; "0" read as true |
| `jobs`     | Priorities, failed jobs and an archive         | Failures marked done; batches skipped; old files break     |
| `readings` | A summary for a period and a yearly average    | Mean of means; generator read twice; last day left out     |

The files are in `cases/`: the project before (`base/`), the files that change (`change/`), the
description, the key, and `proofs.py`. `evaluate.py check` shows that each fault is real and
separate: its proof fails on the change, passes once that fault alone is fixed, and is not affected
by the other fixes. The key also holds a claim for each case that looks like a fault and is not.

`jobs-fixed` and `search-fixed` are the same changes without their faults. They show what each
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
