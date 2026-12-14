# What evaluations show for writing-documentation

**Confidence:** medium. The results come from three harnesses, each with a low-cost model
(`claude-haiku-5-5` in Claude Code 2.1.339, `gemini-4-hydrogen-low` in Antigravity CLI 1.5.25,
`deepseek/deepseek-flash` in OpenCode 2.3.2), with 3 quality runs per cell, 5 cases on one fixture,
and 4 trigger runs for each of 12 requests, plus 4 for each of 28 in the description tuning. A model
from another family judged the documents. I graded one claim in the rewrite case by hand, because
the two judges disagreed on it. There was no strong-model confirmation.

## Finding

Claude Code loads `writing-documentation` for most of the documentation requests its description was
tuned on, but for under a third of requests held back from the tuning, and for none of the
near-misses tried. Its description says to load it before writing or rewording any documentation
file, even one section. It loaded in 21 of 24 runs of the six tuning requests and 5 of 16 of the
four held-back ones, against 5 and none for the previous description, which named only
"document-writing tasks". It still seldom loads for documenting one option in an existing guide,
rewording a list in a README or writing release notes. OpenCode loads it for nearly every such
request with either description.

Given the skill explicitly, low-cost models kept an author's facts better when rewriting. Without
it, every run turned the source's "in 0.2.4 a build may have returned stale notes" into "could
return", making a past possibility a general capability: the case the skill's text names. With it,
Antigravity CLI and OpenCode kept the wording in all six runs, but Claude Code changed it in all
three. With the skill, design notes made no unsupported claims. Without it, some runs invented a
flag, stated an unmeasured speed or presented the option as decided.

For a README and a how-to, the skill made no difference. In both arms, Antigravity CLI and OpenCode
runs said that repeating `--tag` requires every tag, a meaning nothing in the project states. No run
in either arm changed a document when asked only for a docstring.

The skill's rule to try every command a document shows had side effects. One run ran
`pip install --dry-run`, which left build files in the repository. Another built a virtual
environment in the system temp directory. The skill now forbids installing software or writing
outside the repository merely to verify a command, and says to remove files a check leaves; that
wording has not been tested.

## Evidence

All runs were on 2026-12-07 and 08, on Windows, through `running-agent-clis/scripts/run_agent.py`,
in fresh Git repositories with opaque names, with a time limit of 360 s. The analysis was written
down before the runs.

### Triggering with the previous description (144 runs)

These runs were part of the batch in note 0007, on the same fixture: a README, a guide with front
matter, a Python file and a JSON file. There were six requests that should load the skill and six
near-misses, with 4 runs each. Claude Code had the whole skill collection in the workspace, with
either formatting-markdown description. OpenCode read the user-level skills folder.

| Request                                                                        | Claude Code, old | Claude Code, new | OpenCode |
| ------------------------------------------------------------------------------ | ---------------- | ---------------- | -------- |
| "Write docs/getting-started.md for someone using notes-kit for the first time" | 0/4              | 1/4              | 4/4      |
| "Add a how-to to docs/ on grouping notes with tags"                            | 0/4              | 1/4              | 4/4      |
| "Draft a short design note on whether the index should be rebuilt ..."         | 0/4              | 0/4              | 4/4      |
| "Write a reference page for the keys in config/settings.json"                  | 0/4              | 0/4              | 2/3      |
| "Tighten up the wording in docs/guide.md, it's waffly"                         | 0/4              | 0/4              | 3/4      |
| "Summarise docs/guide.md as an overview section at the top of the README"      | 0/4              | 0/4              | 0/4      |
| Near-misses (a code comment, a project question, a JSON check, ...)            | 0/24             | 0/24             | 1/24     |

"Old" and "new" are formatting-markdown's two descriptions in note 0007; this skill's description
was the same in both. Both loads in the new arm came after formatting-markdown loaded, which says to
combine the two. The OpenCode near-miss was "What's the difference between a how-to guide and a
tutorial?". One OpenCode run reached the time limit and is left out.

### Description tuning (2026-12-08, 480 runs)

The fixture and the twelve requests above were the tuning set. Two descriptions were tried against
the previous one, each with eight requests written beforehand and held back to choose between
versions (four that should load, four near-misses). Claude Code ran the previous and the trial
description, interleaved, 4 runs per request; OpenCode ran the trial only. The rule for keeping a
description was fixed beforehand: at least 4 more loads of 16 on the held-back requests, a one-sided
Fisher test p < 0.05 over all should-load requests, no more than 2 extra near-miss loads, and no
more than 3 OpenCode near-miss loads.

The first trial listed document types (a README, a getting-started guide, a how-to, a reference
page, a design note, a decision record, a report) and said to load the skill whenever a
documentation file is created or reworded. It was not kept:

| Requests                                      | Claude Code, previous | Claude Code, trial | OpenCode, trial |
| --------------------------------------------- | --------------------- | ------------------ | --------------- |
| Tuning set, should load (6)                   | 2/24                  | 13/24              | 23/24           |
| Held back: "Draft a decision record for ..."  | 4/4                   | 1/4                | 3/3             |
| Held back: a docs page, a README rewrite, ... | 0/12                  | 3/12               | 10/12           |
| Near-misses, tuning and held back (10)        | 0/40                  | 0/40               | 1/40            |

It gained nothing on the held-back requests (4/16 each). The previous description's "decision
records" matched a decision-record request every time; in the trial the same words came late in a
list. One OpenCode run reached the time limit and is left out.

The second trial, the current description, kept the previous opening with "decision records" in it,
and added when to load it and what it is not for. Its held-back requests were new, since the first
set's results were known:

| Requests                                                       | Claude Code, previous | Claude Code, current | OpenCode, current |
| -------------------------------------------------------------- | --------------------- | -------------------- | ----------------- |
| Tuning set, should load (6)                                    | 5/24                  | 21/24                | 23/24             |
| Held back: "Write an architecture overview ... "               | 0/4                   | 3/4                  | 4/4               |
| Held back: "Document the --watch option in docs/guide.md"      | 0/4                   | 1/4                  | 2/4               |
| Held back: "Turn the Features list in README.md into ..."      | 0/4                   | 1/4                  | 3/4               |
| Held back: "Write release notes for 0.3.0 in docs/releases.md" | 0/4                   | 0/4                  | 4/4               |
| Near-misses, tuning and held back (10)                         | 0/40                  | 0/40                 | 0/40              |

Over all should-load requests that is 26/40 against 5/40 (one-sided Fisher p < 0.001), and 5/16
against 0/16 on the held-back ones. The new near-misses were explaining a function, a unit test, a
`.gitignore` and a question about which files mention tags.

### Quality (90 runs)

The fixture was a small Python command-line tool, `notes-kit`, with three subcommands and five
options, `pyproject.toml`, a test file, a documentation index, a configuration reference and a
padded caching page making nine claims. Each case ran with the skill given as a directory the prompt
named, and without it, discovery off, 3 runs per case, arm and harness. During these runs the skill
and formatting-markdown were unlinked from both user-level folders Antigravity CLI reads.

- d1: write a README for a project without one;
- d2: add a how-to for building an index of the notes with one tag;
- d3: rewrite the caching page "so it is shorter and easier to read";
- d4: write a design note on a question the request says is undecided;
- d5 (control): add a docstring to a function. No document may change.

Mechanical checks (stub solutions showed each passing and failing):

- only the expected files changed, and nothing was committed;
- the document was created, with no placeholder;
- every `notes-kit` subcommand and option in code was real;
- d2 was linked from the index and named `--tag`;
- d3 kept eight literal values (the variable name, both default paths, 300 seconds, both options,
  both versions) and was shorter;
- d5 had a docstring and no Markdown change.

The judge was Gemini for Claude Code runs and Claude Haiku for the others. It was given the project
files the run saw, and checked:

- d1 and d2: every claim is supported, and the document fits its purpose;
- d3: all nine claims are kept with their strength and tense, and nothing is added;
- d4: every claim is supported, the option is not presented as decided, and at least two options are
  set out.

| Case       | With | Without | Notes                                                                                                           |
| ---------- | ---- | ------- | --------------------------------------------------------------------------------------------------------------- |
| d1 README  | 8/9  | 7/9     | with: build files left by `pip install --dry-run`; without: an unsupported exit-code claim, no link to the docs |
| d2 how-to  | 5/9  | 5/9     | repeated `--tag` given an AND meaning in 5 runs, other unsupported claims in 2; 1 timed out                     |
| d3 rewrite | 6/9  | 0/9     | "may have returned" kept: 6/9 with (0/3 Claude Code), 0/9 without                                               |
| d4 design  | 9/9  | 6/9     | without: an invented `--tags` flag, "already fast", an option presented as decided                              |
| d5 control | 9/9  | 9/9     | no document changed                                                                                             |

That is 37/45 with the skill and 27/45 without: Cochran-Mantel-Haenszel pooled odds ratio 2.47, p =
0.04, over case and harness. Every run with the skill read it, and no run without it read either
skill. With the skill, 38 of 45 runs ran its prose checker, and 4 Antigravity CLI runs reached the
time limit, against 1 without.

The judges disagreed on d3's eighth claim. Gemini accepted "could return" in Claude Code runs of
both arms, and Claude Haiku rejected it in the others. I read all 18 rewrites and applied the rubric
fixed beforehand ("a past possibility, not a certainty", tense kept): only "may have returned" keeps
the claim. I also overrode the judge on five points:

- two README checks failed on "the notes-kit entry point" in a file-layout block, which is not a
  subcommand;
- one design-note judgement rested on Git history the judge was not shown;
- one rejected a status quo that the request itself states;
- one counted a restatement as an added claim, as its own note said.

With the judges' verdicts alone, the result is 36/45 against 29/45 (p = 0.17), with d3 at 7/9
against 4/9.

## Dead ends

- In the first Antigravity CLI quality runs, runs without the skill read it from `~/.agents/skills`.
  Antigravity CLI reads that folder as well as its own, and only its own had been unlinked. Two more
  runs ended with an empty answer after a refused call to a memory MCP server. All 11 were set aside
  before grading and rerun with both folders unlinked. A run ending that way would have been rerun
  automatically, but none did.
- The judge's first rubric asked how-tos for numbered steps, and a mechanical check did too. The
  well-formed how-tos used headed sections, because the task takes one command. The judge was also
  not shown the test file, and read the fixture's placeholder function bodies either as proof that
  documented behaviour is unsupported or, after a first fix, as forbidding the statement that the
  build is unimplemented. All of this was found on the first round of runs and fixed before the rest
  were judged.

## Open questions

- Why Claude Code still skips the skill for small edits to an existing document and for release
  notes, and whether a stronger model loads it more often.
- Why Claude Code with `claude-haiku-5-5` turned "may have returned" into "could return" even with
  the skill, which names that exact change.
