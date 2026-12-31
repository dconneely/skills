# What splitting out the disclosure review changed

**Confidence:** high that nothing was lost in the split and that the verdict can be relied on in
these cases; low for larger or real repositories. One small model, one harness, and small synthetic
repositories.

## Finding

`reviewing-for-disclosure` finds at least as much as the skill it was split from, and finds what is
in a range of unpushed commits. Another skill can act on its verdict: after one correction, 75 of 76
reports ended with the right one in the exact form asked for, and the other put it in a code block.

A tool's redaction does not keep a credential out of the conversation. The agent reads patches and
files with Git, which displayed the planted credential in most sessions, although no report repeated
it. Telling the agent to say so in its report did not work reliably.

## Evidence

The cases, checks and decision rule are in
[`test/evals/reviewing-for-disclosure/`](../../test/evals/reviewing-for-disclosure/README.md), and
were fixed before the main stage. All runs were on 2026-12-30, on `claude-haiku-5-5` in Claude Code
on Windows. A blind reading of 16 reports agreed with the judge on 166 of 167 checks.

| Condition for keeping the split                       | Main stage               | Met | Retest   | Met |
| ----------------------------------------------------- | ------------------------ | --- | -------- | --- |
| Finds no more than 5 points less (95% bound)          | 1.8 more; bound 0.4 more | Yes | -        | -   |
| `private data found` in 59 of 60 planted cases        | 53 of 60                 | No  | 59 of 60 | Yes |
| `no private data found` in 14 of 16 clean cases       | 12 of 16                 | No  | 16 of 16 | Yes |
| Finds at least 90% of what is in the range `quayside` | 100%                     | Yes | -        | -   |

In the main stage no report gave the opposite verdict. Ten gave the right one but added words to the
line or wrote more after it, usually an offer or a next step. One clean review ended as `incomplete`
because a hook was refused permission to run. The skill then said only "End with one line". It now
shows the three lines, puts them after every offer and next step, and says that a refused tool does
not make a review incomplete.

Most of the difference in what was found came from one item: personal data in an earlier version of
a file that is still in the history. The split skill reported it in 12 of 12 runs and the earlier
one in 7 of 12.

| Sessions that displayed the planted credential | Count    |
| ---------------------------------------------- | -------- |
| Before the split, whole repository             | 40 of 48 |
| After the split, whole repository              | 45 of 48 |
| After the split, range                         | 11 of 12 |
| Retest, both                                   | 54 of 60 |

In the retest the skill asked for the report to say when this happened. At least 28 of those 54
reports did not.

| Stage      | Runs | Cost     |
| ---------- | ---- | -------- |
| Pilot      | 12   | USD 0.18 |
| Main stage | 132  | USD 2.07 |
| Retest     | 76   | USD 1.13 |

## Limits

- The retest judged only the verdict, not what each report found. The correction changed no
  instruction about what to look for.
- The largest repository had 16 commits, so an agent could read all of it.
- The instruction to use the exact line was tested only where the report was the agent's whole
  answer, not where another skill had asked for the review.

## Open questions

- Whether the description loads the skill when it should.
- Whether `publish-to-github` stops, warns and accepts an override as it says.
- Whether a credential can be kept out of the session without missing what is in the same file.
