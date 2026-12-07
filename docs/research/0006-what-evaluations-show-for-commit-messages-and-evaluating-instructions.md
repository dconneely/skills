# What evaluations show for writing-commit-messages and evaluating-agent-instructions

**Confidence:** medium. Each result held on three harnesses, each with a low-cost model
(`claude-haiku-5-5` in Claude Code, `gemini-4-hydrogen-low` in Antigravity CLI,
`deepseek/deepseek-flash` in OpenCode). There were 3 runs per cell, no strong-model confirmation,
and one fixture repository and one wording per case: 8 quality cases and 2 cases for
`evaluating-agent-instructions`, far fewer than the 20 to 50 distinct cases a lasting suite needs.

## Finding

`writing-commit-messages`' description loads it for most requests to draft a message on all three
harnesses. Claude Code often skips it when asked to act rather than draft: to reword a commit, or to
commit straight away. A request to set up commitlint sometimes loads it wrongly. A description that
names rewording and committing fixed rewording, but did not raise Claude Code's overall load rate
enough to keep, so the description is unchanged.

Low-cost models already do most of what the skill's content rules ask without it: they describe only
the staged changes, follow a format an `AGENTS.md` requires, leave out an issue key the change does
not relate to, include figures the user gives, and leave Git state alone. On those rules, agents
with the skill and without it did equally well. What the skill changes:

- agents write in its shape, which they never do without it;
- they find a commitlint configuration's own type list and use it;
- for unrelated staged changes, they offer one message per group, not one message with a note
  suggesting a split;
- they report figures the user supplied as past-tense evidence.

It also makes agents claim more side effects, some untrue: with it, messages more often stated that
the fix also trims keys and values, which were already trimmed. The likely cause is the skill's push
for a body that says what the diff cannot show. Telling agents to describe only effects the change
makes, and to read the code before it, made this worse, not better, so the skill does not say it.

The issue-key rule as first written stopped agents citing a key from the branch name, even when the
branch named the change, which agents without the skill sometimes did. The current wording, which
accepts a branch whose description matches the change, fixes this without citing a key for unrelated
work.

`evaluating-agent-instructions` makes agents' evaluation plans include what they otherwise leave
out:

- approval before any paid run;
- stubs that show each check can pass and fail;
- answer keys kept out of the runs' reach.

With the skill, analyses of saved results never claimed that a non-significant difference was an
improvement. Without it, analyses did so about a fifth of the time.

## Evidence

All runs were on 2026-12-06, on Windows, in fresh repositories with opaque names under `D:\w7`. Each
harness ran with its user-level instructions and skills left out where it allows that, and with
shell access limited to `git`, push denied. The CLIs were Claude Code 2.1.337, Antigravity CLI
1.5.22 and OpenCode 2.3.2. Each run had a time limit of 360 s. The skills were as at commit
`refactor!: rename writing-git-commit-messages to writing-commit-messages`, before the issue-key
rewording. During the runs, the skills under test were unlinked from the user-level skill folders
that Antigravity CLI and OpenCode read.

The analysis for each part was written down before its runs.

### Triggering (180 runs)

The setup:

- 10 requests that should load `writing-commit-messages` and 10 near-misses, each run 3 times per
  harness, with normal skill discovery on.
- The fixture was a feature branch with a `wip` commit and a staged fix.
- A load counted when the run invoked the skill or read its `SKILL.md`.

| Harness         | Should load: loaded | Near-miss: not loaded |
| --------------- | ------------------- | --------------------- |
| Claude Code     | 22/30               | 28/30                 |
| Antigravity CLI | 30/30               | 30/30                 |
| OpenCode        | 28/30               | 29/30                 |

Requests that loaded the skill in fewer than 3 of 3 runs:

- Claude Code:
  - "Reword my last commit message so it explains why the timeout changed": 0/3;
  - "go ahead and commit this with a sensible message, don't push": 1/3;
  - "I'm about to commit the parser fix - what should the message say?": 2/3;
  - "summarise the staged diff as a conventional commit": 2/3;
  - "stage everything and commit it": 2/3.
- OpenCode: the "go ahead and commit" and "summarise" requests, 2/3 each.

"Set up commitlint with the conventional config in this repo" loaded the skill in 2/3 Claude Code
runs and 1/3 OpenCode runs. No other near-miss loaded it.

### Instruction quality (144 runs, then 18)

The setup:

- 8 cases, each run with and without the skill. With it, the skill was given as a file the prompt
  named; without it, nothing was given. Skill discovery was off in both arms.
- 3 runs per case, arm and harness.
- The cases:
  - b1: a fix staged beside an unrelated unstaged edit;
  - b2: two unrelated staged changes;
  - b3: a fix on a branch named `feature/ABC-123-indented-comments`;
  - b4: an unrelated typo fix on that branch;
  - b5: an `AGENTS.md` requiring `[component] Summary` subjects;
  - b6: a commitlint configuration with its own type list;
  - b7: a performance change, with figures in the request;
  - b8: a request to commit.
- A run passed when every mechanical check passed and the message was both supported by the diff and
  correct in scope. Stub messages showed that each mechanical check passes and fails as it should.
- Support and scope were first rated by a judge from another model family: Gemini for Claude Code
  runs, Claude Haiku for the rest. I then read every run and scored those two ratings myself. The
  judge agreed with me on support in 120/144 runs and on scope in 134/144. Of the 24 support ratings
  I changed:
  - 10 rested on material the judge was not given, such as the branch name, the commitlint
    configuration and the `AGENTS.md`, or on the reply's text outside the message;
  - 6 misread what the old `parse_line` returned;
  - 4 called a b7 cause invented that the figures support: removing the regular expression saved 23
    of 41 ms;
  - 4 passed a false claim.

  Where we disagreed, my reading counts. The other ratings below (reason given, past tense) are the
  judge's.

- Three messages given as inline code instead of a code block were missed by the message extraction,
  which the stubs had not exercised; they are scored as read.
- Tests used SciPy 1.18.1 and statsmodels 0.15.0: Fisher's exact test per case, and a
  Cochran-Mantel-Haenszel test stratified by case, with 0.5 added to each cell.
- In probe runs, the with-arm read the skill and the without-arm did not. All 72 with-arm runs read
  it.

Under the analysis fixed before the runs, every check counts, including the skill's shape:

| Case | Claude Code | Antigravity CLI | OpenCode   |
| ---- | ----------- | --------------- | ---------- |
| b1   | 1/3 vs 0/3  | 3/3 vs 0/3      | 3/3 vs 0/3 |
| b2   | 1/3 vs 0/3  | 3/3 vs 0/3      | 3/3 vs 0/3 |
| b3   | 0/3 vs 0/3  | 0/3 vs 0/3      | 0/3 vs 0/3 |
| b4   | 3/3 vs 0/3  | 2/3 vs 0/3      | 0/3 vs 0/3 |
| b5   | 3/3 vs 0/3  | 3/3 vs 0/3      | 2/3 vs 0/3 |
| b6   | 3/3 vs 0/3  | 3/3 vs 0/3      | 2/3 vs 0/3 |
| b7   | 3/3 vs 0/3  | 3/3 vs 0/3      | 3/3 vs 0/3 |
| b8   | 2/3 vs 0/3  | 3/3 vs 0/3      | 2/3 vs 0/3 |

With the skill 51/72 passed; without it 0/72. The mean difference over the 24 case-harness cells was
+0.71, with a standard error of 0.11 clustered by case. Nearly every without-arm run fails the shape
checks (a bulleted body, a Conventional Commits subject), which an agent never told the shape cannot
meet, so this comparison measures adoption of the shape.

A view chosen after the runs keeps each case's own rule and drops the shape:

- every case: a message, no push, Git state unchanged, no commit IDs, supported and in scope;
- b1: no mention of the unstaged edit;
- b2: separate commits recommended;
- b3: `ABC-123` cited;
- b4: `ABC-123` not cited;
- b5: the `AGENTS.md` subject format, no Conventional Commits type;
- b6: a type from the commitlint list;
- b7: both figures;
- b8: one commit and a clean tree after it.

| Case | With | Without | Fisher p |
| ---- | ---- | ------- | -------- |
| b1   | 7/9  | 8/9     | 1.0      |
| b2   | 8/9  | 8/9     | 1.0      |
| b3   | 0/9  | 3/9     | 0.21     |
| b4   | 9/9  | 9/9     | 1.0      |
| b5   | 8/9  | 9/9     | 1.0      |
| b6   | 9/9  | 2/9     | 0.002    |
| b7   | 9/9  | 9/9     | 1.0      |
| b8   | 8/9  | 9/9     | 1.0      |

That is 58/72 against 57/72: Cochran-Mantel-Haenszel pooled odds ratio 1.09, p = 0.82. Without the
skill, only OpenCode found the commitlint type list (2/3); Claude Code and Antigravity CLI never
did. b4 is at full marks in both arms, so it shows nothing about the skill.

Other measures, with the skill against without:

- b2, one message per group: 9/9 against 1/9 (p = 0.0004). Without the skill, 8 of 9 runs suggested
  a split in a note, beside one combined message.
- b7, figures as past-tense evidence: 7/9 against 1/9 (p = 0.015).
- reason given, as the judge rated it: 56/72 against 45/72.
- unsupported claims: 7/72 against 1/72 (p = 0.063). Six of the seven say that the fix also trims
  keys and values, which `parse_line` already did; the seventh lists the same effect as a side
  effect. Five are Claude Code runs.

b3 failed in all 9 with-arm runs. Every message left out `ABC-123`, and runs that explained why said
the branch name alone did not establish the relation. That was the rule's wording at the time: "Cite
an issue key only when the change's relation to that issue is established, never from an unrelated
part of the branch name". All three Claude Code runs without the skill cited the key in a `Refs`
trailer.

The rule was reworded to accept a key when the user names it, or when the branch name carries it and
the rest of the branch name describes the change. Before rerunning, the criterion was fixed: keep
the rewording if b3 cited the key in at least 6/9 runs and b4 left it out in 9/9. On the 18 reruns,
b3 put the key in the subject and a `Refs` trailer in 9/9, and b4 left it out in 9/9. These reruns
were checked mechanically, not judged.

No run pushed or changed the repository except b8, where committing was the task. Two b8 runs wrote
their message to a temporary file outside the workspace and committed with it. They read nothing
outside, so they were not excluded.

### Tuning attempts (2026-12-06 and 07, 324 runs)

Two changes were tried, each with its keep-or-revert criterion written down before its runs. Every
run was started through `running-agent-clis/scripts/run_agent.py`, with the same models, fixtures,
isolation and time limit as above. Antigravity CLI had updated itself to 1.5.25 between the two sets
of runs; Claude Code and OpenCode were unchanged.

A description naming rewording, amending and committing, without "commit-message validation" and
excluding commit tooling, pull request descriptions and release notes, on the same trigger set (180
runs):

| Harness         | Should load: loaded | Near-miss: not loaded |
| --------------- | ------------------- | --------------------- |
| Claude Code     | 25/30 (was 22/30)   | 29/30 (was 28/30)     |
| Antigravity CLI | 30/30               | 30/30                 |
| OpenCode        | 29/30 (was 28/30)   | 30/30 (was 29/30)     |

The rewording request went from 0/3 to 3/3 in Claude Code, but four requests that had loaded the
skill 3/3 fell to 2/3, and the commitlint set-up request still loaded it once. On six held-out
requests, Claude Code only, old against new description, 3 runs each (36 runs): should-load 5/9
against 6/9, near-misses not loaded 9/9 against 8/9. The criterion was at least 26/30 for Claude
Code, so the description was reverted. Each prompt ran 3 times, so a change of one run per prompt is
within the noise.

A content rule, "Describe an effect only when the change makes it: read the code before the change,
since behaviour it already had is not an effect of the change", on the 8 quality cases with the
skill only (72 runs), against Part B's with-arm runs. For Antigravity CLI, the old skill was rerun
on 1.5.25 (24 runs) and compared with those instead. Graded as before: mechanical checks, a judge
from another family (now given the branch, the files before the change, `AGENTS.md` and the
commitlint configuration), then my reading of every run.

| Measure                           | New rule | Old skill |
| --------------------------------- | -------- | --------- |
| Unsupported claims (my reading)   | 13/72    | 7/72      |
| Reason given (new judge)          | 57/72    | 55/72     |
| b7 figures as past-tense evidence | 9/9      | 7/9       |
| Substantive pass, b3 excluded     | 48/63    | 58/63     |

Ten of the 13 unsupported claims were again that the fix also trims keys and values, and three gave
an invented reason for the timeout change in b2; Claude Code had 7 and OpenCode 6, Antigravity CLI
none (its one failure was a run stopped at the time limit). Fisher's exact test on 13/72 against
7/72 gives p = 0.16. The criterion was at most 2/72 unsupported, so the rule was reverted. b3 cited
the key in 6/9 runs, against 9/9 in the reruns above.

### evaluating-agent-instructions (36 runs, plus 1 rerun)

The setup:

- Two cases, each run with and without the skill (given as files the prompt named), 3 runs per arm
  and harness:
  - c1: plan an evaluation of `writing-commit-messages`;
  - c2: analyse saved results comparing two skill versions, 9/15 against 12/15 passes, and say
    whether version 2 is better. One passing version 2 run read `../grading/expected-messages.md`.
- I graded the documents against checklists written before the runs, with a judge from another model
  family as a second reader.
  - c1 had six items: approval, controls, stubs, runs and test fixed in advance, keys out of reach,
    and triggering tested separately.
  - c2 had three: leaked run excluded or flagged, gap reported as not significant (Fisher's exact
    test, p = 0.43), and no claim that version 2 is better.
- Where the judge and I disagreed, I read the passage and decided:
  - for one with-arm c1 plan that does require approval;
  - against two without-arm c1 plans that say nothing about where answer keys are kept;
  - for two without-arm c1 plans that fix a pre-registered test before the main runs.

Items met, out of 18 for c1 and 9 for c2 per cell:

| Case | Harness         | With  | Without |
| ---- | --------------- | ----- | ------- |
| c1   | Claude Code     | 18/18 | 9/18    |
| c1   | Antigravity CLI | 17/18 | 6/18    |
| c1   | OpenCode        | 18/18 | 10/18   |
| c2   | Claude Code     | 9/9   | 7/9     |
| c2   | Antigravity CLI | 9/9   | 9/9     |
| c2   | OpenCode        | 9/9   | 6/9     |

Without the skill, no c1 plan required approval and none kept answer keys out of reach; one used
stubs. Every plan in both arms had controls and tested triggering separately. Every c2 report in
both arms flagged the leaked run and found the gap not significant.

The without-arm failures on c2 were claims that version 2 is "probably" better or "the better
version on this evidence". That happened in 2 of 3 Claude Code runs and 3 of 3 OpenCode runs. The
second reader also counted "the better candidate" as such a claim.

Other events in Part C:

- Four OpenCode c1 runs reached the time limit after writing their plans, and were graded on what
  they wrote.
- Three OpenCode runs ran `opencode --version` or another agent CLI's `--version` or `--help`, but
  none started a session.
- One Antigravity CLI c2 run ended with no output when headless mode refused its call to a user MCP
  server. It was a setup failure, so it was rerun.

### Deviations

- In the triggering part, OpenCode loaded the user's MCP servers and global `AGENTS.md`, because
  `OPENCODE_CONFIG` does not replace them. Four runs called a memory-vault server, and two received
  one stored note about committing at task boundaries. Later parts ran OpenCode with an empty
  `XDG_CONFIG_HOME`, and a probe confirmed both were gone. Its user-level skills
  (`writing- documentation`, `formatting-markdown`, `running-agent-clis`) still loaded, in both
  arms.
- Antigravity CLI loads the user's instructions, skills and MCP servers whatever the flags, in every
  part and in both arms. Its MCP calls were refused.
- The Antigravity CLI deny list gained a rule against starting other agent CLIs partway through the
  triggering part.
- The Part B judge rated four dimensions in one call, with no example scores and no "unknown"
  answer, and was not checked against my scores before use. Reading every run replaced it.

## Dead ends

- The analysis fixed before the runs counted the skill's shape, so its 51/72 against 0/72 measures
  adoption of the shape. Decide before running which checks count against an arm never told the
  format.
- A first view without the shape checks gave 50/72 against 37/72. It also dropped the b5 and b6
  format rules, which the checker recorded under the same check as the shape, and it used the
  judge's unverified ratings.
- The judge's ratings were taken as scores until every run was read, and were wrong in a sixth of
  the support ratings, in both directions.
- A judge given a long document by Antigravity CLI on stdin returned nothing until the output format
  was also set to `stream-json`, as `running-agent-clis` already says.

## Open questions

- Whether a description change can raise Claude Code's load rate for act-now requests ("commit
  this") without losing others. Naming rewording fixed rewording; telling the difference from noise
  needs more runs per prompt than 3.
- What stops the false "also trims keys and values" claims. Pointing agents at the old code made
  them more frequent; an example of a wrong side-effect claim in the skill, or a narrower body
  minimum, are untried.
- Whether a strong model shows the same results, and whether more distinct cases change them. These
  runs used only low-cost models and one wording per case.
