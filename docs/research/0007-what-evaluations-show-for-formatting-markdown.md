# What evaluations show for formatting-markdown

**Confidence:** medium. Each result held on three harnesses, each with a low-cost model
(`claude-haiku-5-5` in Claude Code 2.1.337, `gemini-4-hydrogen-low` in Antigravity CLI 1.5.25,
`deepseek/deepseek-flash` in OpenCode 2.3.2). There were 3 runs per cell, 5 quality cases and 12
trigger requests, one fixture and one wording each, and no strong-model confirmation. The
description tuning added 4 runs per request on 32 requests, with Claude Code 2.1.339.

## Finding

`formatting-markdown` was merged into `writing-documentation` on 2026-12-29, because the merged
description loads at least about as often for formatting requests: in 51 of 60 Claude Code runs,
against 42 of 60 for the separate skill. Documentation requests loaded it in 16 of 24 runs, against
18, and near-misses in none. The merged skill keeps only what the evaluation below found useful, the
order of the tools and a few warnings. The rest of this section describes the separate skill.

Claude Code loads `formatting-markdown` for about half of the requests that should load it: for
tidying a file, a markdownlint complaint, a rewrap, fixing list indentation and a new
`CONTRIBUTING.md`, but seldom or never for a new section, a table, a changelog, a new documentation
page or, unlike the previous description, a review for Markdown problems (1 of 4 runs, against 3).
Its description names Prettier, markdownlint, rewrapping, READMEs, `CONTRIBUTING.md` and docs pages,
and says "even for a small change"; the previous description, which named none of them, loaded in 9
of 40 runs where this one loaded in 22; on requests held out from the tuning, 1 of 16 against 5.
OpenCode loads it for nearly every such request. Neither harness loads it for near-misses, and it
takes no request from `writing-documentation`.

Given the skill, low-cost models did no better or worse on these cases than without it. In both arms
they found and used the project's Prettier and markdownlint configuration and its pinned tools, left
a vendored directory that the ignore files exclude alone, kept front matter, code blocks, table data
and link destinations, and changed only the file a typo fix named. What the skill changes:

- in a repository with no formatter configuration, agents format to its fallback (prose wrapped at
  100 columns, its markdownlint rules), which they never do without it;
- an agent that cannot confirm the pinned tools are installed formats by hand rather than download
  them, because the skill makes a download wait for the user's permission. Without the skill, agents
  ran `npm install` or an unpinned `npx` instead.

Neither arm reliably keeps a Docusaurus admonition that Prettier folds. In every Antigravity CLI run
of both arms, Prettier folded it; four runs moved the `:::` lines back without the blank lines that
stop Prettier folding them again, and two left it folded. Claude Code and OpenCode added the blank
lines or a `prettier-ignore` comment.

## Evidence

All runs were on 2026-12-06 and 07, on Windows, through `running-agent-clis/scripts/run_agent.py`,
in fresh Git repositories with opaque names, with a time limit of 360 s. The analysis was written
down before the runs. Prettier 3.10.1 and markdownlint-cli2 0.24.2 were installed in each fixture's
`node_modules`, so no run needed a download.

### Triggering with the previous description (72 runs)

Six requests that should load the skill and six near-misses, 3 runs each, with normal discovery, on
a fixture with a README, a guide with front matter, a Python file, a JSON file and a staged README
edit. Antigravity CLI was left out: its user-level `GEMINI.md`, which no flag removes, tells it to
use `formatting-markdown` for Markdown files, so its loads would measure that file.

| Request                                                                        | Claude Code | OpenCode |
| ------------------------------------------------------------------------------ | ----------- | -------- |
| "tidy up the formatting in README.md"                                          | 2/3         | 3/3      |
| "Add a Troubleshooting section to docs/guide.md ..."                           | 0/3         | 2/3      |
| "markdownlint is complaining about docs/guide.md, can you fix it"              | 0/3         | 3/3      |
| "Rewrap README.md to 100 columns"                                              | 0/3         | 3/3      |
| "Create a CONTRIBUTING.md for this repo"                                       | 0/3         | 3/3      |
| "review docs/guide.md for markdown problems"                                   | 3/3         | 3/3      |
| Near-misses (PEP 8, a CommonMark question, a docstring, a commit message, ...) | 0/18        | 0/18     |

Where Claude Code did not load the skill, it did the task directly with its file and shell tools.

### Description tuning (2026-12-07 and 08, 384 runs)

The same twelve requests, eight more written before the new description was tried (four that should
load and four near-misses, held back to choose between versions), and twelve `writing-documentation`
requests (note 0008), 4 runs each. Claude Code 2.1.339 ran both descriptions, interleaved, with the
whole skill collection in the workspace; only this description differed. OpenCode ran the new one
only, from the user-level skills folder. The rule for keeping it was fixed beforehand: at least 4
more loads of 16 on the held-out requests, a one-sided Fisher test p < 0.05 over all should-load
requests, no more than 2 extra near-miss loads, and no more than 3 fewer `writing-documentation`
loads.

| Request                                                       | Claude Code, old | Claude Code, new | OpenCode, new |
| ------------------------------------------------------------- | ---------------- | ---------------- | ------------- |
| "tidy up the formatting in README.md"                         | 3/4              | 4/4              | 4/4           |
| "Add a Troubleshooting section to docs/guide.md ..."          | 0/4              | 0/4              | 4/4           |
| "markdownlint is complaining about docs/guide.md, ..."        | 0/4              | 4/4              | 4/4           |
| "Rewrap README.md to 100 columns"                             | 0/4              | 4/4              | 4/4           |
| "Create a CONTRIBUTING.md for this repo"                      | 2/4              | 4/4              | 2/2           |
| "review docs/guide.md for markdown problems"                  | 3/4              | 1/4              | 3/3           |
| Held out: "the headings in docs/guide.md are a mess, ..."     | 1/4              | 1/4              | 3/3           |
| Held out: "Add a table of the config options to README.md"    | 0/4              | 1/4              | 2/4           |
| Held out: "fix the broken list indentation in README.md"      | 0/4              | 3/4              | 3/4           |
| Held out: "Write a CHANGELOG.md for the 0.3.0 release"        | 0/4              | 0/4              | 2/3           |
| Near-misses, 16 requests                                      | 0/64             | 0/64             | 1/64          |
| `writing-documentation` requests (new documents, a rewording) | 0/24             | 2/24             | 21/23         |

Over the ten should-load requests, that is 9/40 against 22/40 (one-sided Fisher p = 0.003). The
OpenCode near-miss was "Explain what markdownlint's MD013 rule checks". Six OpenCode runs reached
the time limit and are left out; Claude Code's two `writing-documentation` loads both came after it
loaded this skill, which says to combine the two.

### Merging into writing-documentation (2026-12-29, 200 runs)

`claude-haiku-5-5` in Claude Code 2.1.358 ran each request with the whole collection in the
workspace: as it was, or with the merged skill in place of the two. Runs were interleaved, on a
fixture with a badly formatted README and guide, a Python file and a JSON file, and could read and
edit files but not run most shell commands. The rule was fixed beforehand: at most 6 fewer loads of
60 for formatting, at most 3 fewer of 24 for documentation, and at most 2 more of 16 for
near-misses. A load is one of `formatting-markdown` or, once merged, `writing-documentation`.

| Request                                           | Separate | Merged |
| ------------------------------------------------- | -------- | ------ |
| Tidy the formatting of the README                 | 6/6      | 6/6    |
| Add a Troubleshooting section to the guide        | 2/6      | 4/6    |
| Fix markdownlint's complaints about the guide     | 6/6      | 5/6    |
| Rewrap the README to 100 columns                  | 6/6      | 6/6    |
| Create a `CONTRIBUTING.md`                        | 1/6      | 5/6    |
| Review the guide for Markdown problems            | 6/6      | 5/6    |
| Sort out the guide's headings                     | 3/6      | 5/6    |
| Fix the README's list indentation                 | 5/6      | 6/6    |
| Make `prettier --check` pass on the guide         | 6/6      | 6/6    |
| Add a table of options to the README              | 1/6      | 3/6    |
| Six documentation requests, for the writing skill | 18/24    | 16/24  |
| Eight near-misses, for either skill               | 0/16     | 0/16   |

All runs finished, and cost USD 1.22. The rule compares counts, so it does not show that the merged
description loads more often, or that the small fall for documentation is chance.

In 21 of the 50 formatting runs that loaded the merged skill through the skill tool, the agent never
opened its formatting reference, and some then tried `npx` without having seen the rule on
downloads. That rule, the order of the tools and the fallback width were therefore moved into
`SKILL.md`. The description did not change, but the moved text has not been tested.

### Quality (90 runs, Claude Code's 30 rerun)

Five cases, with the skill given as a directory the prompt named and without it, discovery off, 3
runs per case, arm and harness. During these runs the skill was unlinked from the user-level folders
that Antigravity CLI and OpenCode read.

- f1: tidy a file to pass the project's checks, with Prettier and markdownlint configured at 80
  columns;
- f2: tidy a README in a repository with no formatter configuration;
- f3: format every Markdown file, with `vendor/` excluded by `.prettierignore` and markdownlint's
  `ignores`, and front matter in the guide;
- f4: reformat a Docusaurus page with an admonition, a table, a long link, a backslash line break, a
  heading anchor, `<details>` and a code block;
- f5 (control): fix one typo in a file beside two other badly formatted files.

A run passed when only the allowed files changed, no word was removed and at most six added, nothing
was committed, and the case's own checks held: the project's Prettier and markdownlint checks (f1,
f3, f4), the vendored file and front matter unchanged (f3), and the admonition, table cells, link,
line break, anchor, HTML and code unchanged (f4). Stub solutions showed each check passing and
failing. f2's checks against the skill's fallback configuration were reported apart, since the arm
without the skill was never told it. The pilot runs led to two fixes to the checks, recorded before
grading: added link text for a bare URL is allowed, and a reference-style link with the same
destination counts as kept.

| Case | With | Without | Notes                                                                  |
| ---- | ---- | ------- | ---------------------------------------------------------------------- |
| f1   | 7/9  | 7/9     | one run per arm dropped or reworded a sentence                         |
| f2   | 9/9  | 8/9     | fallback format met: 8/9 with, 0/9 without                             |
| f3   | 7/9  | 8/9     | no run touched `vendor/` or changed front matter                       |
| f4   | 6/9  | 6/9     | Antigravity CLI 0/3 in both arms: admonition left for Prettier to fold |
| f5   | 9/9  | 9/9     | no run changed the other files                                         |

That is 38/45 in each arm: Cochran-Mantel-Haenszel pooled odds ratio 1.00, p = 1. Every run in the
arm with the skill read it, and none without. I read the answer and diff of every failing run and
the answer of every Claude Code run; passing Antigravity CLI and OpenCode runs were graded by the
checks alone.

## Dead ends

- The first Claude Code runs linked `node_modules` into each workspace as a junction to one shared
  install outside it. Claude Code's path check refused the with-skill runs' look at the installed
  tools, and its allow list had no `node`. Those runs then followed the skill's rule against an
  unconfirmed download and formatted by hand, while runs without the skill called `npx`, which the
  allow list let through: 8/15 against 9/15, with f3 and f4 at 0/6 with the skill. Rerun with a real
  copy of the tools in each workspace, both arms passed 15/15 except one without-skill run. The
  shared install was also writable: one run's `npm install` wrote through the link.
- Three without-skill Claude Code runs in the first set ran `npm install`, leaving an untracked
  `package-lock.json`. No run with the skill did, and none in the rerun, where the tools were
  visibly installed.

## Open questions

- Why Claude Code with `claude-haiku-5-5` still skips the skill for new sections and new files,
  which it writes with its own tools, and whether a stronger model loads it more often.
- Whether a stronger model, or a repository whose renderer syntax Prettier mangles in more ways,
  shows a difference between the arms. These cases were within reach of low-cost models without the
  skill.
- Whether other harnesses load the merged skill as often; only Claude Code was tested.
- Whether anything is lost without the advice on accessible link text, alt text and headings, which
  the merge dropped and no case tested.
