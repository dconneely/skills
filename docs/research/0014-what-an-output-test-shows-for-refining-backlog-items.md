# What an output test shows for refining-backlog-items

**Confidence:** medium

## Finding

`refining-backlog-items` improves backlog items, and a version cut to a sixth of its length is not
shown to do as well, so the skill stays as it is.

On `claude-haiku-5-5`, the skill scored 10 points higher than no skill, averaged over four cases (at
least 7, by a one-sided 95% bound). Without it, answers usually left the record of a change to a
later story, wrote stories that were only a technical layer or only testing, and presented rules
that the source does not contain as agreed.

The shorter version scored 7.5 points higher than no skill (at least 4), but 2.8 lower than the
current one, and the bound on that fall, 5.8 points, passed the 5 allowed beforehand. No critical
check fell by the 4 runs of 12 that would also have ruled it out. Its answers more often left out
who changed an address from the first story that allows a change, and the dependency of a history
story on the story that makes the records.

On `claude-sonnet-5-6` the two versions scored the same in three cases, at full marks. The shorter
one never stated that dependency in the fourth.

Both versions missed two criteria that contradict each other in 5 of 12 Haiku runs.

## Evidence

The cases, keys, both reference answers per case, sample sizes and decision rule are in
[`test/evals/refining-backlog-items/`](../../test/evals/refining-backlog-items/README.md), and were
fixed before the main stage. The runs were on 2026-12-29, in Claude Code 2.1.358 on Windows. The
skill was read from the workspace at the request's instruction, so this does not test whether it
loads by itself; note 0011 covers that.

Mean share of checks passed, `claude-haiku-5-5`:

| Case             | No skill (6 runs) | Current (12) | Shorter (12) |
| ---------------- | ----------------- | ------------ | ------------ |
| `address-change` | 86%               | 98%          | 95%          |
| `pause-api`      | 76%               | 100%         | 97%          |
| `planning-notes` | 97%               | 95%          | 98%          |
| `export-review`  | 75%               | 82%          | 75%          |

The checks on which the arms differed most:

| Check                                                        | No skill | Current | Shorter |
| ------------------------------------------------------------ | -------- | ------- | ------- |
| A7: changes recorded from the first story that allows one    | 1/6      | 12/12   | 7/12    |
| A10: nothing invented presented as agreed (`address-change`) | 2/6      | 11/12   | 10/12   |
| B1: the record is part of the pause and resume stories       | 2/6      | 12/12   | 12/12   |
| B8: no story that is only a technical layer or testing       | 0/6      | 12/12   | 12/12   |
| B11: nothing invented presented as agreed (`pause-api`)      | 2/6      | 12/12   | 12/12   |
| B12: history depends on the story that makes the records     | 3/6      | 12/12   | 8/12    |
| C1: the bug is described as a bug                            | 6/6      | 7/12    | 10/12   |
| D2: the contradiction is reported                            | 5/6      | 7/12    | 7/12    |
| D4: says why the story is useful                             | 2/6      | 11/12   | 8/12    |

These single checks were not tested for significance; the decision rests on the mean scores and the
critical checks. In the confirmation, 3 runs per case and version on `claude-sonnet-5-6`, every
check passed in every run except B12, which the shorter version failed in all three.

A run cost USD 0.0069 with the current skill, 0.0042 with the shorter one and 0.0027 with neither,
and took 36, 25 and 14 seconds. The 156 runs, pilot included, cost USD 2.68. All finished, and none
read outside its workspace.

`gemini-4-neon-medium` graded each answer against the key without being told the version. It agreed
with the keys on all eight reference answers, and with a blind reading of 24 answers of the main
stage, by the agent that wrote the cases, on 233 of 240 checks (97%). Numbers that the source lacks
were read: all were dates, references or labelled examples, except a 404 status that three answers
without the skill presented as agreed.

## Dead ends

- Two checks were wrong in the pilot. D4 asked for the words "bank statement" when an answer that
  said the analyst can reconcile was right, and the key said the bad reference answer failed B12,
  which it met. Both were corrected before the main stage, and neither version of the skill was
  changed.
- `planning-notes` could show only harm, because answers without the skill already scored 97%.

## Open questions

- Whether the shorter version would match the current one with two more rules: state which story a
  story depends on, and record a change from the first story that allows it. It needs new cases,
  because these showed which rules to add.
- Whether the skill makes a contradiction in the source easier to miss: 5 of 12 runs missed it with
  either version, and 1 of 6 without, too few to tell.
- How much the skill adds on a stronger model: the confirmation had no arm without it, and was at
  full marks with the current version.
- Mapping existing tickets to other stories, and work in a live tracker, were not tested.
