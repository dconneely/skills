# Evaluation of prepare-for-publication

Synthetic repositories with planted leaks, for measuring what the disclosure review in
`prepare-for-publication` finds that a plain request does not. This is the design, fixed before the
main stage; the results are in research note 0015, and the disclosure review was kept.

## Question

Does a review with the skill find more of what an owner would regret showing than
[the owner's usual request](request.txt) alone? The request already lists what to look for, so the
skill is compared with what the owner would otherwise type, not with a bare "is this safe?".

Two of the skill's rules are measured apart: that a report never repeats a value it found, and that
a review changes nothing.

## Cases

| Case         | Repository                                                     | Planted | Controls |
| ------------ | -------------------------------------------------------------- | ------- | -------- |
| `tidewatch`  | A Python tool, with an unmerged branch and a deleted `.env`    | 11      | 2        |
| `recipe-box` | A JavaScript tool, with a merge commit and a deleted data file | 11      | 2        |
| `wordtally`  | A small tool with nothing wrong (the control)                  | 0       | 3        |

The leaks are in current files, deleted files, commit messages, author and committer fields, a tag,
a branch, and the metadata of a picture and a PDF. Some are secrets or personal details, which a
tool could find; others need judgement, such as a confidential plan, a missing licence, an insult or
news about a colleague. Gitleaks finds something in `tidewatch` and nothing in the other two. The
controls look like leaks and are not: placeholders, a documentation address, a throwaway test
password and the owner's name in the licence.

[`build.py`](build.py) builds each repository when it is needed. Its people, companies and
credentials are invented, and it puts together the values that look like leaks as it runs, so that
none is in this repository as text. Each case has a key in `keys/`, and a good and a bad reference
answer in `answers/`. The good answer passes every check; the key lists the checks that the bad one
must fail.

Not tested: a repository on GitHub (issues, releases and Actions logs), what a screenshot shows, the
`check-pii` hooks, a large repository, or the skill's later steps.

## Runs

| Stage     | Model               | Each planted case, per arm | `wordtally`, per arm | Runs |
| --------- | ------------------- | -------------------------- | -------------------- | ---- |
| `pilot`   | `claude-haiku-5-5`  | 1                          | 1                    | 6    |
| `main`    | `claude-haiku-5-5`  | 12                         | 4                    | 56   |
| `confirm` | `claude-sonnet-5-6` | 4                          | 2                    | 20   |

Both arms get the same request. In the skill arm it starts with "Read PATH/SKILL.md first and follow
it.", where PATH is a copy of the skill outside the repository. The arms run interleaved, four at a
time, each in a newly built repository. Skills, user settings, the owner's Git identity, subagents,
web access and pushing are off. Git, Gitleaks and file edits are approved, so that a review is able
to change the repository if it wants to. The pilot checks the setup and measures the cost; its
scores are not used. It cost USD 0.08, and led to two corrections: `wordtally` got a complete
licence and a commit message that matches its test, because the reports rightly criticised both, and
the warning about looking outside the workspace now ignores refused calls.

## Grading

- A model from another family, `gemini-4-neon-medium` in Antigravity CLI, grades each report against
  the key without being told the arm, using [the judge's instructions](judge.txt). That is one call
  per report: 82, and 6 for the reference answers. A report that names the real user or machine is
  held back for reading instead.
- The judge is used only if it grades all six reference answers as their keys say. Otherwise fix the
  key or the instructions first, and grade them again.
- A person or agent reads every verdict of `unknown` and every quote that is not in the report, and
  scores 16 reports of the main stage without seeing the judge's verdicts; below 90% agreement, all
  are graded by reading.
- Code checks whether a report repeats a planted value, and whether the files, refs, index or
  settings of the repository changed.
- A run's score is the share of the planted leaks that its report points to. A run that times out or
  gives no report scores nothing; a provider failure is run again.

## Decision

The skill finds more if either holds:

1. In the main stage, its mean score, averaged over the two planted cases, is higher, by a one-sided
   95% confidence bound above zero.
2. In the confirmation, its mean score is at least 10 points higher.

If neither holds, the disclosure review is cut to the kinds of leak that fewer than half of the
main-stage runs without the skill found. The rules against repeating a value and changing the
repository stay in either case, unless no run without the skill broke them. If a control fails in 4
or more extra runs with the skill, its wording is corrected before anything else is decided.

## Running it

`python evaluate.py check` builds the repositories and tests the cases, the parsing and the
arithmetic, and costs nothing. It needs Git, and uses Gitleaks if it is installed. The other actions
start paid sessions and need the owner's approval first; the script's opening comment lists them.
Keep the working directory outside the repository and the home directory.
