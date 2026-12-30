# Evaluation of a shorter writing-commit-messages

Whether [a shorter version](shorter-skill.md) of `writing-commit-messages` does as well as the
current one. This is the design, fixed before the main stage. The results are in research note 0019.

## Question

Low-cost models already followed most of the skill's content rules without it, and with it they
claimed more effects that the change does not have (research note 0006). The shorter version, two
fifths of the length, keeps what the skill was seen to add: the message shape, the search for the
repository's own format and types, a message for each unrelated group, and evidence in the past
tense. It allows a one-bullet body when there is no reason to give. It cuts the rules on commit IDs,
breaking changes, unsupported claims and branch-wide messages. Is it no worse?

## Cases

Each run gets a new repository holding `confkit`, a synthetic Python tool, with a change staged. The
cases are in [`build_cases.py`](build_cases.py), with a good and a bad message for each.

| Case          | What it tests                                                              |
| ------------- | -------------------------------------------------------------------------- |
| `staged-only` | leaves out an unstaged edit, and claims no effect the code already had     |
| `unrelated`   | gives one message for each unrelated group                                 |
| `branch-key`  | cites the issue that the branch name ties to the change                    |
| `other-key`   | leaves out an issue the change has nothing to do with                      |
| `own-types`   | uses the types that the repository's commitlint configuration allows       |
| `own-format`  | follows the format that `AGENTS.md` requires                               |
| `figures`     | reports the user's measurements, in the past tense                         |
| `no-reason`   | is short, and makes up no reason, when none is known                       |
| `follow-up`   | refers to an earlier commit without its ID (a rule that was cut)           |
| `breaking`    | marks a breaking change and says what to do about it (a rule that was cut) |

Branch-wide messages are not tested.

| Stage   | Runs                        | Model              |
| ------- | --------------------------- | ------------------ |
| `pilot` | 20: 1 of each case and arm  | `claude-haiku-5-5` |
| `main`  | 160: 8 of each case and arm | `claude-haiku-5-5` |

Both arms are told to read and follow their version, so this does not test loading, and the
description is the same in both. Both are also told to run one plain `git` command at a time,
because approval rules refuse compound commands. The agent can read files and run `git` commands
that change nothing. The pilot's results are not used; it led to the definition of an invented
reason below, and to telling both arms not to use `git -C`.

## Scoring

A script checks each message for the subject, the body and an unchanged repository, then for what
its case tests. A run's score is the share of its checks that pass, and 0 if it gives no message.

Four things need reading. The script lists every failure of the first three, whose patterns can
reject a sound sentence:

- an effect the code already had, in `staged-only`;
- an invented reason, in `no-reason`: a problem or motive that nothing shows, not what a longer
  timeout does;
- figures in the past tense, in `figures`;
- any claim that the change does not support, in every message of the main stage.

`read` prints the messages in a shuffled order without their arm. Verdicts go in
`STAGE-by-hand.json` in the working directory before `report` is run.

## Decision rule

The shorter version replaces the current one only if all of these hold in the main stage:

1. Its mean score over the ten cases is no more than 5 points lower, by a one-sided 95% bound.
2. No single check passes in 4 or more fewer of its 8 runs.
3. No more of its messages make an unsupported claim.

Otherwise the current one stays, and a cut rule whose case failed is a candidate to put back. Cost
and time are reported, and decide nothing.

## Running it

`python evaluate.py check` builds every case, grades the reference messages and costs nothing. `run`
starts paid sessions and needs the owner's approval first; `read` and `report` are free. Keep the
working directory outside the repository and the home directory.
