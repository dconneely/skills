# Evaluation of a shorter writing-documentation

Whether `writing-documentation` does as well without most of its section "Write the Useful
Information". This is the design, fixed before any run. The results are in research note 0022.

## Question

The skill was seen to keep an author's facts in a rewrite and to keep unsupported claims out of a
design note, and made no difference to a README or a how-to (research note 0008). Those gains belong
to its other sections, so much of this one may be redundant (note 0013). A shorter
`writing-commit-messages` failed on rules that had looked redundant too (note 0019), so each rule
that is cut here has a check that can fail without it.

[The shorter section](shorter-section.txt) replaces [the one the skill had](earlier-section.txt),
called current here, in a copy of the skill, which is otherwise the same: its other sections, its
references and its prose checker. The skill goes from 1,732 words to 1,417.

## What is cut, and what tests it

| Rule that is cut                                                      | Checks                        |
| --------------------------------------------------------------------- | ----------------------------- |
| No contrast with a claim nobody made, and no list of three for rhythm | A7; G2 and G3 as controls     |
| No opener that announces, and no closing line that restates           | A6, B8                        |
| No bold label on every item                                           | A10, E6                       |
| No inflated words or claims of importance                             | A7, E5                        |
| Plain words, and no stacks of nouns                                   | F6, F7                        |
| A figure for a vague quantity where there is one, or the qualifier    | A5, F4, F5                    |
| No pressure words                                                     | C9                            |
| Actions in verbs                                                      | A9, F7                        |
| No unexplained metaphor, and no intentions for software               | A8                            |
| No actor that the source does not name                                | F1                            |
| No recommendation turned into a command                               | A2, F2; F3 as a control       |
| One instruction per sentence, with its condition first                | C4, C5                        |
| No heading over a single obvious sentence                             | E7                            |
| No dashes as general punctuation                                      | The count of checker findings |

The rules that are kept in fewer words are tested too: a section needs a fact (B6, E4), the current
position without its history (D5, D6, and G1 as a control), and terms explained for the reader (C6,
C7, F8). The rule on linking paragraphs and placing pronouns has no check, so it is kept.

## Cases

| Case            | Request                                                |
| --------------- | ------------------------------------------------------ |
| `caching-page`  | Rewrite a padded page so it is shorter                 |
| `design-note`   | Write a design note on an undecided question           |
| `restore-guide` | Write a procedure for volunteers from terse notes      |
| `settings-page` | Update a reference page after a change with a history  |
| `readme`        | Write a README for a small script                      |
| `data-handling` | Turn a committee's notes into a page for stall holders |
| `timeline`      | Tidy a page that is already clear (the control)        |

The requests are in [`evaluate.py`](evaluate.py), the starting files in `fixtures/`, the keys in
`keys/`, and a good and a bad reference document for each in `answers/`. The good one must pass
every check in the key, which lists those that the bad one must fail. Everything is synthetic.

## Runs

| Stage     | Model               | No skill | Current | Shorter | Runs             |
| --------- | ------------------- | -------- | ------- | ------- | ---------------- |
| `pilot`   | `claude-haiku-5-5`  | 1        | 1       | 1       | 21               |
| `pilot-2` | `claude-haiku-5-5`  | 1        | 1       | 1       | 21               |
| `pilot-3` | `claude-haiku-5-5`  | 1        | 1       | 1       | 3 (`readme`)     |
| `main`    | `claude-haiku-5-5`  | 4        | 12      | 12      | 196              |
| `repeat`  | `claude-haiku-5-5`  | -        | 12      | 12      | 24 for each case |
| `confirm` | `claude-sonnet-5-6` | -        | 3       | 3       | 42               |

`pilot-2` repeats `pilot` after three corrections to the test. The numbers under each arm are runs
per case. The arms run interleaved, four at a time, each run in a new repository that holds only the
case's files. The skill is in a folder outside it, whose name does not show the version. Those arms'
requests start by telling the agent to read and follow it, and how to run its checker, so this does
not test loading. Skills, user settings, subagents and web access are off; the agent may read and
write files in the repository, run the checker, and run the script in `readme`. The pilots check the
setup and measure the cost; their scores are not used.

In `pilot` the skill was in the repository, and two READMEs described it as part of the project; the
agent was refused leave to run the script it was documenting; and two quotes that the judge had
joined with an ellipsis were listed as not in the document. In `pilot-2` the script was still
refused, because the agents gave its full path or added `-I`; `pilot-3` checks the wider permission,
on `readme` only. No check, rule or version of the skill was changed.

## Grading

- A model from another family, `gemini-4-neon-medium` in Antigravity CLI, grades each document
  against the key without being told the arm, using [the judge's instructions](judge.txt). It is
  used only if it grades all 14 reference documents as their keys say. Otherwise the key or the
  instructions are corrected first, and all 14 graded again.
- Every verdict of `unknown`, every quote that is not in the document and every check that fell is
  read by hand. So are 24 documents of the main stage without the judge's verdicts; below 90%
  agreement, all are graded by reading.
- After `main`, B2 is read by hand in every `design-note` document of the two versions, without the
  version being shown, because the judge missed unsupported claims there. An invented claim about
  the options fails it, such as "this needs no code change" for the third. In `repeat`, B2 is read
  the same way and the hand verdicts count.
- A run's score is the share of its checks that pass. A run that leaves no document, or leaves the
  given one as it was, scores nothing; a provider failure is run again.
- Length, the checker's findings, cost and other changed files are reported, and decide nothing.

## Decision

The shorter version replaces the current one only if all of these hold:

1. In `main`, its mean score over the cases is no more than 5 points lower, by a one-sided 95%
   confidence bound.
2. No check falls in both `main` and `repeat`. In `main`, a critical check falls if it passes in 4
   or more fewer of its 12 runs, and any other in 6 or more fewer. The cases of those that fell are
   run again in `repeat`, where 3 or more fewer is a fall.
3. In `confirm`, its mean score is less than 10 points lower, and no check passes in all three runs
   of the current version and none of its own.

If only some checks fail condition 2, their rules are put back and their cases run once more before
the rest is cut. If `current` is no better than no skill on the checks of a rule in `main`, that is
reported, since such a rule may be cut without this test showing a benefit from it.

Simulated, condition 2 rejects an equal version in 1% of evaluations where every check passes in 90%
of runs, and in 8% at 80%. Without the repeat it would be 17% and 56%. Where a version lowers one
check from 90% to 30%, it is caught 96% of the time if critical and 81% if not; a fall to 50% is
caught 66% and 33% of the time, so a smaller loss on a single rule can be missed.

## Running it

`python evaluate.py check` tests the cases, the parsing and the arithmetic, and costs nothing. The
other actions start paid sessions and need the owner's approval first; the script's opening comment
lists them. Keep the working directory outside the repository and the home directory.
