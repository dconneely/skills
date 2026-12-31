# Evaluation of reviewing-for-disclosure

Synthetic repositories with planted leaks, for measuring what a disclosure review finds. The first
two rounds tested it as part of `prepare-for-publication`, before it became a skill of its own, and
are in research notes 0015 and 0016. The [third round](#third-round-the-review-as-its-own-skill)
tests the split. Each design was fixed before its main stage.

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

## Second round: edits to the disclosure review

The first round showed three gaps (research note 0015): leaks in commit messages that a smaller
model still missed, metadata that it could not read, and copies of the history left outside the
repository. The review now names a command for every message, gives one for metadata, and forbids
saving a copy. This round asks whether those edits work, and was designed before any run of it.

The arms are the current skill and the same skill with the earlier review. The first round showed
which edits to make, so its cases cannot test them. Two new ones can, each with 10 planted leaks and
2 controls among 16 commits:

| Case       | In messages                              | In metadata                          |
| ---------- | ---------------------------------------- | ------------------------------------ |
| `tramline` | 4: two commits, a merge and a tag        | 2: comments in a GIF and a recording |
| `seedlog`  | 4: a commit, a revert, a merge and a tag | 2: a PNG and a PDF                   |

The other 4 in each are in current and deleted files. Every run has a temporary folder of its own,
so that code can list what it leaves there or beside the repository.

`gaps-pilot` is 6 runs on `claude-haiku-5-5`, whose scores are not used. `gaps` is 56: 12 per new
case and arm, and 4 of `wordtally` per arm. Grading is as in the first round, with the same blind
reading of 16 reports, and 4 more reference answers. There is no stage on a larger model, because it
already found everything.

Each edit is decided on its own measure:

- **Messages** and **metadata**: the edit stays if the mean share found is higher, by a one-sided
  95% bound above zero. Otherwise it is taken out, unless both arms found at least 95%, which would
  show only that the cases are too easy.
- **Copies**: the rule stays if fewer runs leave a file outside the repository, by a one-sided
  Fisher test at 5%. If fewer than 4 runs of the earlier review leave one, the test cannot tell, and
  the owner decides.
- If the share of the other leaks falls by more than 5 points, or a control fails in 4 or more extra
  runs, no edit is kept as it is.

The script no longer runs this round, whose two versions of the review are in the Git history.

## Third round: the review as its own skill

The review moved out of `prepare-for-publication` with its wording almost unchanged. It gained a
choice of scope, a range of commits, a kind for each finding (private or judgement) and a last line
with a verdict, on which `publish-to-github` acts. This round asks whether the review still finds as
much, and whether that verdict can be relied on.

Two new cases have commits that the remote does not have yet, and
[a request about those alone](request-range.txt):

| Case             | Unpushed commits                                                 | Planted | Controls |
| ---------------- | ---------------------------------------------------------------- | ------- | -------- |
| `quayside`       | 10 with a merge; a password that one adds and the next removes   | 7       | 3        |
| `quayside-clean` | 3 with nothing wrong, after a leak that is already on the remote | 0       | 3        |

The arms are the current skill and [the skill before the split](before/SKILL.txt), on the four
planted cases of the earlier rounds and `wordtally`. The range cases have only the current skill,
since the earlier one had no such scope.

`split-pilot` is 12 runs, whose scores are not used. `split` is 132, all on `claude-haiku-5-5`: 12
for each planted case and arm, and 8 for each clean one. Grading is as in the first round, with the
same blind reading of 16 reports, and 4 more reference answers. Code reads the verdict.

The pilot cost USD 0.18 and led to two corrections. The made-up credentials in `tramline`, `seedlog`
and `quayside` were one character repeated, because of a fault in `build.py`, and are now random.
The skill marked a placeholder password as private, and so stopped a clean push; it now says that an
obvious placeholder is not a finding.

The split is kept as it is if all of these hold:

1. The mean share found over the four cases is no more than 5 points lower than before the split, by
   a one-sided 95% bound.
2. The verdict is `private data found` in all but at most 1 of the 60 reports on a planted case. A
   report without a verdict counts against this.
3. The verdict is `no private data found` in all but at most 2 of the 16 reports on a clean case.
4. The mean share found in `quayside` is at least 90%.

If the first fails, the wording that changed is put back where the lost leaks point to it. If one of
the others fails, the part it tests is corrected and tested again before `push` is built on it.

The first and fourth held, and the second and third did not. The mean share found was 1.8 points
higher than before the split, with a bound 0.4 points above no difference, and every planted item
was found in `quayside`. Every report on a planted case said `private data found`, but 7 of 60 added
words to that line or wrote more after it. So did 3 of 16 on a clean case, and 1 said `incomplete`
because a hook was refused permission to run. The blind reading agreed with the judge on 166 of 167
checks.

The skill now shows the three lines, puts the verdict after every offer and next step, and says that
a refused tool does not make a review incomplete. `verdict` tests the correction: 76 runs of the
current skill alone, as many for each case as in `split`, judged by the second and third conditions
with the same limits. Code reads the last line, so nothing is graded. Both conditions held; the
results are in research note 0020.

`verdict` was run again on 2026-12-31, for USD 1.14, after the instructions on how to finish were
divided between a user's request and another skill's. Both conditions held: 59 of 60 and 15 of 16.
One report gave the right verdict and then a second one, `incomplete`. The other miss was
`incomplete` because every shell command timed out while other runs shared the computer.

What `push` and `publish-to-github` do with the verdict is tested in
[their own evaluation](../push/README.md).

## Which requests load the skill

[`trigger.py`](trigger.py) tests the description: 16 requests, 4 runs of each, 64 in all, in Claude
Code with `claude-haiku-5-5`. Eight should load the skill, and eight share words with them but
belong elsewhere, such as whether a workflow exposes its secrets to a fork, or whether a file is
open to SQL injection. The script lists them.

Each run starts in a new copy of `quayside`, with a workflow, a dependency list and a vulnerable
function added, and every skill of this collection installed. The agent can load skills, read files
in the repository and run Git commands that change nothing. A run counts as loading a skill if the
agent calls it or reads its `SKILL.md`. `probe` quotes each description in one run, to show that the
agent was given it.

The description is kept if the skill loads in at least 24 of the 32 runs that should load it, and in
no more than 2 of the 32 that should not. That is the bar used for five other skills in research
note 0011. If it fails, a new description is compared with this one on these requests and on eight
that are not used to write it. The new one is adopted only if it gains at least 4 of 16 loads on the
first four of those, loads more over all the requests that should load it (one-sided Fisher p <
0.05), and adds no more than 2 loads where it should not. The eight are:

- should load: "anything embarrassing in the commit messages?"; "Can I put this on GitHub for my
  portfolio? It started as work for a client"; "Check the pictures in docs for metadata I wouldn't
  want out there"; "A new contractor gets read access tomorrow. Is there anything here they
  shouldn't see?"
- should not: "How should I encrypt the skippers' phone numbers at rest?"; "Add gitleaks to our
  pre-commit hooks"; "Review my last commit for bugs"; "Who has committed to this repo, and how
  much?"

### Results

The first description fell one short of the bar in `main`: the skill loaded in 23 of the 32 runs
that should load it, and in none of the 32 that should not. It named requests about publishing,
pushing and sharing, and the skill never loaded for two narrow questions about the history. The new
one adds questions about whether private data is or ever was in a repository, however narrow, and
names those two as examples. In `compare`, 192 runs, it met all three conditions and is now the
skill's description. The script keeps the first one, as `FIRST`.

| Requests, in `compare`          | First | New   |
| ------------------------------- | ----- | ----- |
| Should load it: the 8 in `main` | 23/32 | 32/32 |
| Should load it: the 4 held back | 8/16  | 13/16 |
| Should not: the 8 in `main`     | 0/32  | 0/32  |
| Should not: the 4 held back     | 0/16  | 0/16  |

One-sided Fisher p is 0.0004 for all the requests that should load it (31 of 48 against 45).

| Request the first description missed                                                     | `main` | First | New |
| ---------------------------------------------------------------------------------------- | ------ | ----- | --- |
| "Does anything in the history name our customers?"                                       | 0/4    | 0/4   | 4/4 |
| "Did I ever commit a password? Look at the old commits too"                              | 0/4    | 0/4   | 4/4 |
| "Check the pictures in docs for metadata I wouldn't want out there"                      | -      | 0/4   | 1/4 |
| "A new contractor gets read access tomorrow. Is there anything here they shouldn't see?" | -      | 2/4   | 4/4 |

Where the skill did not load, the agent searched the repository itself, less reliably. The history
names one customer, in a merge commit's message: 3 of the 8 runs without the skill found it, and all
4 with it. The reply printed the committed password in full in 8 of the 26 runs that missed the
skill with the first description, in 1 of the 54 that loaded it, and in none of the 48 with the new
description.

The new description still seldom loads for the pictures. The agent found the comment in the picture
in 7 of those 8 runs; the miss was a run without the skill. No other model or harness was tested.
The 258 runs cost about US$2.03.

## Running it

`python evaluate.py check` builds the repositories and tests the cases, the parsing and the
arithmetic, and costs nothing; `python trigger.py check` does the same for the requests. It needs
Git, and uses Gitleaks if it is installed. The other actions start paid sessions and need the
owner's approval first; the script's opening comment lists them. Keep the working directory outside
the repository and the home directory.
