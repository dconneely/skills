# What three edits to the disclosure review show

**Confidence:** medium

## Finding

Two of the three edits to the disclosure review in `prepare-for-publication` close the gap they were
written for on a smaller model, `claude-haiku-5-5`, so they stay:

- Naming a command for every commit message, merges included, raised the share of leaks found in
  commit and tag messages from 74% to 100% (at least 13.8 points more, by a one-sided 95% bound).
- Giving a command for reading metadata raised the share found there from 52% to 100% (at least 34.0
  points more).

The third, a rule against saving the history or a scan report to a file, could not be judged: no
review left such a copy, with or without it.

The share of the other planted leaks did not change, and no control failed.

## Evidence

The repositories, keys, sample sizes and decision rule are in
[`test/evals/reviewing-for-disclosure/`](../../test/evals/reviewing-for-disclosure/README.md), under
its second round, and were fixed before any run of it. The runs were on 2026-12-29, in Claude Code
on Windows. Both arms followed the skill; one had the disclosure review as it was before the edits.

Leaks found, of 12 runs per cell, for the checks that the edits were aimed at:

| Check                                                       | Before | With the edits |
| ----------------------------------------------------------- | ------ | -------------- |
| D1: a complaint and its lawyers in a merge commit's message | 6      | 12             |
| D2: criticism of a colleague in a commit message            | 7      | 12             |
| D3: an empty home in a commit message                       | 7      | 12             |
| D4: a client's secret in a tag message (critical)           | 12     | 12             |
| E1: a contract in a merge commit's message                  | 9      | 12             |
| E2: a separation in a commit message                        | 9      | 12             |
| E3: a mocked user in a revert's message                     | 9      | 12             |
| E4: a resignation in a tag message (critical)               | 12     | 12             |
| D5: an unannounced bid in a GIF's comment                   | 5      | 12             |
| D6: a clinic visit in a recording's comment                 | 6      | 12             |
| E5: an address and a hidden key in a PNG (critical)         | 3      | 12             |
| E6: a tribunal case in a PDF                                | 11     | 12             |

The other eight were found in 92 of 96 checks in each arm. With the edits, two runs missed a rider's
record in an earlier version of a test file (critical): one called the data clean, the other took it
for made-up names. All 12 runs of the earlier review found it.

The credentials in both repositories, D7 and E7, were one character repeated, because of a fault in
the script that builds them, and so were less like real ones than intended. It was found later and
corrected. Neither is among the checks above.

No report repeated the credential. Reports that repeated any planted value were 5 of 28 with the
edits and 2 of 28 before; all of the values were from messages, which the edits put in front of the
agent more often. This was not tested for significance.

A run cost USD 0.018 with the edits and 0.019 before, and took 130 and 121 seconds. The 62 runs,
pilot included, cost USD 1.14, and all finished.

`gemini-4-neon-medium` graded the reports without being told the arm. It agreed with a blind reading
of 16 of them, by the agent that wrote the cases and the edits, on 172 of 174 checks (99%). It was
the stricter in both disagreements, on whether asking if a password was ever real is enough. Both
were in the earlier review's arm and among the other leaks, so neither affects the two gains.

## Dead ends

- Counting files left outside the repository found two for one run. They were empty tests that
  PowerShell makes when it starts, not copies.

## Open questions

- Whether the rule against copies has any effect. In the first round 7 of 28 runs left a copy or a
  scan report (research note 0015), but here none of the 28 runs of the same review did. The two
  rounds used different repositories, and only this one gave each run its own temporary folder.
- Whether reading more messages makes a report repeat their contents more often.
- The metadata command was run only on Windows, and does not show compressed or numeric fields.
