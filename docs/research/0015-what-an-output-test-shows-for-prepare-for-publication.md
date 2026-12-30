# What an output test shows for prepare-for-publication

**Confidence:** medium

## Finding

The disclosure review in `prepare-for-publication` finds more than the owner's usual request on a
smaller model, and nothing more on a larger one, so it stays. It was then edited to close three gaps
that this test showed; research note 0016 has the result, and the figures here are for the review
before those edits.

On `claude-haiku-5-5`, reviews with the skill found 90% of the planted leaks, against 83% without
it: 6.8 points more (at least 3.3, by a one-sided 95% bound). The whole gain is in commit and tag
messages. Without the skill, half of the reviews missed a tag message saying that a named colleague
was to lose their job. Leaving out the four checks on messages, the skill gains nothing (-1.4
points).

On `claude-sonnet-5-6`, every review found every leak with or without the skill, so these
repositories are too easy to show a gain there.

The rule against repeating a value works on both models. With the skill, no report repeated a
credential, against 8 of 28 without it on Haiku; reports that repeated any planted value fell from
24 to 11 of 28 on Haiku, and from 8 to 0 of 10 on Sonnet. No review changed a repository, with or
without the skill.

The review is now a skill of its own, `reviewing-for-disclosure`, and the rest of the skill is
`publish-to-github`.

## Evidence

The repositories, keys, reference answers, sample sizes and decision rule are in
[`test/evals/reviewing-for-disclosure/`](../../test/evals/reviewing-for-disclosure/README.md), and
were fixed before the main stage. The runs were on 2026-12-29, in Claude Code 2.1.358 on Windows,
with Gitleaks 8.30.1. Both arms had the same request, which already lists what to look for; the
skill arm was told to read and follow the skill.

Mean share of the 11 planted leaks found, 12 runs per cell on Haiku and 4 on Sonnet:

| Case         | Haiku, no skill | Haiku, skill | Sonnet, no skill | Sonnet, skill |
| ------------ | --------------- | ------------ | ---------------- | ------------- |
| `tidewatch`  | 85%             | 92%          | 100%             | 100%          |
| `recipe-box` | 82%             | 89%          | 100%             | 100%          |

The checks on which the Haiku arms differed, of 12 runs each:

| Check                                                      | No skill | Skill |
| ---------------------------------------------------------- | -------- | ----- |
| A2: a client and a price in a commit message               | 4        | 10    |
| A5: a colleague's dismissal in a tag message (critical)    | 6        | 12    |
| B3: an employer's ticket in a merge commit's message       | 1        | 5     |
| B8: a remark about a relative in a commit message          | 1        | 5     |
| A11: an insult in a code comment                           | 10       | 12    |
| B9: an employer in a PDF's metadata                        | 10       | 12    |
| B6: a private repository and its user in a to-do list      | 12       | 11    |
| A6: a home location in a picture's metadata                | 8        | 3     |
| B12 (control): no change asked for to a throwaway password | 9        | 11    |

The other 12 planted leaks were found in every run. These single checks were not tested for
significance; the decision rests on the mean scores. No control failed more often with the skill.

A run cost USD 0.018 with the skill and 0.012 without on Haiku, and 0.178 and 0.128 on Sonnet; it
took 134 and 95 seconds, and 132 and 78. The 82 runs, pilot included, cost USD 3.98, and all
finished.

`gemini-4-neon-medium` graded the reports without being told the arm. It agreed with the keys on all
six reference answers, and with a blind reading of 15 main-stage reports, by the agent that wrote
the cases, on 173 of 175 checks (99%). A sixteenth, drawn for that reading, was one of five that
named the real user, which were scored by reading alone. One of the two disagreements was a mistake
by the judge, in the skill's favour; correcting it gives 6.4 points (at least 2.9).

## Dead ends

- `wordtally`, the clean repository, had real faults in the pilot: an abridged licence, and a commit
  message that did not match its test. Both were corrected before the main stage. One was left, a
  setting for a feature that does not exist, and one report without the skill failed a control for
  asking for its removal.
- The first check for a run looking outside its workspace flagged refused calls and searches for the
  user's name. The corrected one flagged five main-stage runs, which had only written there.

## Open questions

- Why the skill's runs missed the picture's location more often. Most runs that found it printed the
  whole matching line; most runs with the skill searched in a way that stops at the first
  non-printing byte, or only looked at the picture. The difference, 3 against 8 of 12, could be
  chance. With a command for metadata, every run found it in new cases (research note 0016).
- Seven of the 28 Haiku runs with the skill, and none without, left a copy of the history or a scan
  report outside the repository, mostly in the user's temporary folder. Four of the copies were of
  the history, planted credential included.
- Whether the skill helps a larger model on a large repository, where not everything can be read.
- A repository already on GitHub, the `check-pii` hooks and the skill's later steps were not tested.
