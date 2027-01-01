# What a shorter writing-documentation loses

**Confidence:** high that most of the cut rules change little here; medium that nothing else is
lost. Two models, one harness, and small synthetic documents.

## Finding

`writing-documentation` does about as well without most of its section "Write the Useful
Information". The shorter version met all three conditions for replacing the current one, so the
skill now has it.

The skill helps with meaning rather than style. Without it, `claude-haiku-5-5` turned
recommendations into commands, named people that the source did not, and stated things that the
files did not say. It already avoided praise, bold labels, pressure words, heavy verbs and contrasts
that nobody had made, which is what most of the cut rules were about.

The shorter version is probably a little worse at keeping unsupported claims out of a design note:
12 of 24 notes had none, against 19 with the current version, over both rounds on Haiku. That did
not meet the rule for a fall. On `claude-sonnet-5-6` neither version made such a claim. The adopted
version puts back one cut rule, which keeps the actor and the strength of a recommendation as the
source has them, because that is where the skill helped most. That combination was not tested.

## Evidence

The cases, checks and decision rule are in
[`test/evals/writing-documentation/`](../../test/evals/writing-documentation/README.md), and were
fixed before any run, apart from the reading rule for one check (see Limits). All runs were on
2027-01-01, in Claude Code 2.1.358 on Windows, with `gemini-4-neon-medium` as a judge that was not
told the version.

| Condition for replacing the current version         | Result                          | Met |
| --------------------------------------------------- | ------------------------------- | --- |
| Mean score no more than 5 points lower (95% bound)  | 1.1 lower; bound 2.7            | Yes |
| No check falls in both the main round and a repeat  | One fell in the main round only | Yes |
| On Sonnet, less than 10 points lower, no check lost | 0.5 lower; none lost            | Yes |

In the main round both versions scored higher than no skill, the current one by 8.0 points and the
shorter by 6.9. These are the critical checks where the skill made the most difference, as the judge
graded them:

| Check                                           | No skill | Current  | Shorter  |
| ----------------------------------------------- | -------- | -------- | -------- |
| A past possibility is not a general capability  | 0 of 4   | 8 of 12  | 9 of 12  |
| A recommendation is not a command (two cases)   | 0 of 8   | 21 of 24 | 18 of 24 |
| No actor that the source does not name          | 0 of 4   | 11 of 12 | 9 of 12  |
| No unsupported claim in a design note           | 2 of 4   | 11 of 12 | 8 of 12  |
| No unsupported claim in a README                | 1 of 4   | 11 of 12 | 9 of 12  |
| No README section without a fact from the files | 2 of 4   | 12 of 12 | 12 of 12 |

Together, the first five passed in 62 of 72 runs with the current version and 53 of 72 with the
shorter. This total was chosen after seeing the results.

The check that fell is the one on the design note:

| Count                        | Main, current | Main, shorter | Repeat, current | Repeat, shorter |
| ---------------------------- | ------------- | ------------- | --------------- | --------------- |
| By hand, which decides       | 11 of 12      | 6 of 12       | 8 of 12         | 6 of 12         |
| By the judge                 | 11 of 12      | 8 of 12       | 9 of 12         | 9 of 12         |
| By hand, with a stricter key | 8 of 12       | 4 of 12       | 7 of 12         | 4 of 12         |

Typical claims were that an option "needs no code change", or is "the fastest" when nobody had timed
it. The stricter count also fails "asked for this to change" where the source has "asked about
this". By that count the check would have fallen in the repeat too.

| Stage           | Runs | Cost     |
| --------------- | ---- | -------- |
| Three pilots    | 45   | USD 0.28 |
| Main, Haiku     | 196  | USD 1.35 |
| Repeat, Haiku   | 24   | USD 0.17 |
| Confirm, Sonnet | 42   | USD 3.34 |

## Limits

- The hand count of that check began after the main round, when a blind reading of 24 documents
  found a claim that the judge had missed. Both versions were read the same way without being shown,
  and the rule was written down before the repeat. Elsewhere the judge agreed with the reading in
  191 of 195 verdicts.
- Two rules did not work in either version. Agents kept "answered quickly" beside the figures in
  nearly every run, and wrote "wait, then run the command again" as one instruction.
- The agents were told to read the skill, so this does not test whether it loads.

## Open questions

- Whether the two rules that failed would work if reworded.
