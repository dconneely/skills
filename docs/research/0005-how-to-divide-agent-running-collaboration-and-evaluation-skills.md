# How to divide the skills for running, collaborating with and evaluating agents

**Confidence:** medium - the published skills and guidance were read in full where cited, and the
local findings were checked against this repository's and doc-kit's evaluation notes, but the
command-line facts drawn from third-party skills were not rerun here, and one source (SkillsBench)
was seen only through summaries.

Surveyed on 2026-12-05. Scope: published skills that start or talk to another agent CLI, published
guidance on evaluating agents and skills, and the evaluation method already recorded in this
repository (research notes 0003 and 0004, `docs/howto/run-skill-evals.md`) and in doc-kit v0.16.0
(`docs/research/0009-how-the-agent-evals-compare-with-published-guidance.md`,
`docs/howto/run-the-agent-evals.md`). Method: read each source, and compare its advice with what the
local evaluation runs found.

## Finding

The evidence supports three skills divided by layer, not by how the other agent is reached:

1. `running-agent-clis`: the mechanics of one agent CLI: start it without a terminal, choose its
   model, pass it a prompt, constrain what it may do, capture what it did, and stop it. It takes
   over `configuring-agent-harnesses`, whose permission and sandbox rules are the same facts seen
   from the other side, and keeps its per-harness reference files and dated fact format.
2. `collaborating-with-other-agents`: the protocol between two agents: roles, the brief, untrusted
   output, read-only review, round limits and dispositions. It works over an attached pane (Herdr,
   tmux) or a fresh CLI run per turn, and leaves both transports' mechanics to other skills.
3. An evaluation skill: design, isolation, sample size and statistics, grading, model choice and
   reporting. It states requirements, such as a fresh workspace and a tool-call log per trial, and
   leaves how each CLI meets them to `running-agent-clis`.

Every published skill read mixes the first two layers for one CLI, and every one that supports a
second CLI repeats its mechanics per CLI: Trail of Bits' `second-opinion` keeps one invocation file
per provider beside a shared workflow, which is the per-harness reference shape
`configuring-agent-harnesses` already has. Mechanics go stale with CLI releases (Gemini CLI reached
end of life for many accounts in 2026; Codex removed `codex mcp-server`), while the protocol and the
evaluation method do not, so keeping them apart limits what each release touches.

The evaluation skill should be named for agent instructions, not only skills, for example
`evaluating-agent-instructions`. doc-kit's evaluations, the longest-running ones the owner has, test
an `AGENTS.md` stanza and document templates rather than a skill, and use the same method. Skill
triggering is one part of it, measured separately from output quality.

### What each skill should hold

**`running-agent-clis`:**

- Per harness, in `references/<harness>.md`: the non-interactive command, model selection and how to
  list models, how the prompt is passed, how stdin is closed, the permission and sandbox flags, how
  user-level configuration is left out and where that fails, the output format and how to extract
  the final answer and tool calls, the timeout, and Windows quirks. Each fact tagged with version,
  platform and date, as now.
- Across harnesses, in `SKILL.md`: write the prompt to a file with a file tool rather than
  interpolating it into a shell command; close stdin unless the prompt goes through it; enforce a
  wall-clock limit and kill the whole process tree; prefer deny rules to allow lists where a refused
  command would end the session; give a reviewer a read-only sandbox, not only an instruction; and
  read the output and diagnostics, since an exit status of 0 does not prove the task completed.
- A cross-platform runner script is justified here, not in the evaluation skill: both other skills
  need it, `codex-delegate` wraps `codex exec` for the same reasons (closed stdin, timeout with
  process-tree kill, a result file), and each local evaluation rebuilt it.
- Out of scope: subagents built into a harness, such as Claude Code's Agent tool.

**`collaborating-with-other-agents`**, beyond what it holds now:

- Delegation as well as review: when to hand work to another agent (mechanical, well-specified work,
  where tokens cost more than judgement) and when not to (architecture, security review, root-cause
  debugging, small fixes), with a brief file of context, goal, constraints and acceptance criteria.
- A round limit for review and revision, and completion detected by process exit or a done marker
  carrying a nonce, never by matching text the reply could contain.
- Agreement between agents is not proof, and a refused tool call in the other agent's session is a
  gap in coverage, not an absence of findings.
- An optional structured review output (findings with location, priority and confidence), so
  findings can be compared across reviewers.

**The evaluation skill:**

- Design: capability and regression evaluations kept apart; tasks drawn from real failures; a
  control for each behaviour, where it must not happen; near-miss prompts for triggering; and a
  reference solution or a good and a bad stub per task, to show the task can be passed and the check
  can fail. A task that fails in every trial is more often broken than hard.
- Arms: no instructions, or the previous version, run like for like and interleaved; forced loading
  (instruction quality) measured separately from discovery (triggering), triggering first.
- Isolation: a fresh workspace per trial with an opaque name; answer keys, graders and earlier
  results outside every workspace's tree; nothing used for grading inside the skill directory;
  user-level configuration left out or recorded; a probe and per-trial read counts showing the arm
  read what it should.
- Sample size: distinct cases matter more than repeats of one. Start with 2 or 3 cases while the
  skill is changing, aim for 20 to 50 tasks for a stable suite, and use 3 trials to see a change
  that flips most sessions or 15 per case and arm, with Fisher's exact test per case or a stratified
  test across cases, to compare rates. With many tasks, compare arms by paired per-task differences
  with clustered standard errors.
- Metrics: pass@k where one success suffices, pass^k where every run must succeed; completion rate
  beside the pass rate; time and tokens on passing runs only; provider failures excluded and rerun,
  model hangs counted.
- Grading: deterministic checks on the outcome, not the path, first; a model grader only where
  judgement is needed, with a rubric per dimension, an "unknown" option, structured output, and
  agreement with human scores checked before relying on it; a judge from a different model family
  from the one evaluated where possible; blind comparison of two versions; and every transcript
  read, with the scorer fixed and all saved logs rescored when a reading disagrees.
- Models: bulk runs on a low-cost model and confirmation on a strong one; at least two models and,
  where possible, two harnesses, because a skill's effect depends on both; weaker models where
  strong ones are at the ceiling or recover from bad instructions; the baseline rerun when a model
  changes. Model names belong in the run record and the harness references, not the skill.
- Existing tools to use where they fit: `claude plugin eval` for Claude Code plugins, Anthropic's
  `skill-creator` for Claude Code skill evaluations and description tuning.
- It takes over `authoring-skills/references/evaluation.md`, and `authoring-skills` drops its
  evaluation trigger. `docs/howto/run-skill-evals.md` keeps only what is specific to this
  repository: the owner's approval, where scratch files go, the research note, the hooks, and each
  skill's local verifiers.

## Evidence

Running and collaborating with agent CLIs:

- Trail of Bits, [`second-opinion`][tob] (CC BY-SA 4.0; ideas cited, no text copied). One workflow
  in `SKILL.md`, one invocation file per provider (`codex`, `agy`, `gemini`). The prompt is written
  to a file and "never" pasted into an expanding shell command; Codex and Gemini read it from stdin,
  `agy` takes it as one argument, which can exceed the argument size limit. Codex runs with
  `--sandbox read-only`; automatic approval of writes is forbidden. An explicit user model is kept;
  an unavailable default falls back once, disclosed. `agy` "can exit zero after denying a tool", so
  output and diagnostics are both read, and a denied inspection is a coverage gap. Agreement between
  reviewers is not treated as proof. Written for POSIX shells only.
- WenyuChiou, [`codex-delegate`][codex-delegate] (MIT). Delegate when "token cost outweighs judgment
  cost"; not for architecture, security review or root-cause debugging. Briefs are files with
  Context, Goal, Constraints and Acceptance sections. A wrapper (`run_codex.sh`, `run_codex.ps1`)
  closes stdin, after a 25-minute hang of raw `codex exec` with stdin open, kills the process tree
  on timeout with exit 124, and always writes a result file; the calling agent still reviews the
  diff. On Windows it calls `node codex.js` directly to avoid quoting through npm's `.cmd` shim, and
  must not be wrapped in `Start-Process`. Its token savings are stated as uncontrolled estimates.
- Elio2000, [`herdr-peer-review`][herdr-peer-review] (MIT). One implementer and one reviewer; the
  reviewer starts with `codex --ask-for-approval never --sandbox read-only`. Long prompts go through
  a stdin file, because a long `pane run` command line is truncated. Completion is detected by
  process exit or Herdr's agent status, not by matching output text, which the review itself can
  contain; a unique marker separates the reply from the echoed prompt. Review rounds stop at 3.
- maxto, [`agent-mux`][agent-mux] (MIT). tmux transport, with payloads over 2 KB passed as files and
  replies closed by markers carrying a nonce. Read-only workers are a convention in the task text,
  not enforced; the channel is "not an authenticated channel". Linux, macOS or Windows Subsystem for
  Linux only.
- This repository's research note 0003 and doc-kit's `run-the-agent-evals.md` record the local
  mechanics the published skills confirm: an open stdin hangs `agy -p` and stalls `claude -p`;
  `claude` has no timeout flag; `agy` deny rules rather than an allow list, since an allow list ends
  the session at the first refused command; `--setting-sources project,local` leaves out user-level
  configuration only for sessions outside the home directory, `agy` cannot leave out
  `~/.gemini/GEMINI.md`, and OpenCode needs `OPENCODE_DISABLE_CLAUDE_CODE=1`; and no more than 3 or
  4 concurrent shell-heavy sessions on Windows.

Evaluating agents and skills:

- Anthropic, [_Demystifying evals for AI agents_][anthropic-evals], 2026-01-09. Terms (task, trial,
  grader, transcript, outcome); deterministic graders where possible; outcome rather than path;
  clean environment per trial, after a model read git history from earlier trials; pass@k and pass^k
  chosen by need; 20 to 50 tasks from real failures to start; controls for over- and
  under-triggering; a reference solution per task; a task failing every trial is usually broken;
  model graders calibrated against people, given an "unknown" option and one dimension each; read
  transcripts. It names no grader or subject model.
- Agent Skills, [_Evaluating skill output quality_][agentskills-evals]. 2 or 3 cases to start;
  assertions written after the first outputs; with-skill and without-skill (or previous version)
  arms; clean context per run; evidence quoted for every PASS; scripts for mechanical checks; blind
  comparison; mean and standard deviation, meaningful only with several runs. It does not cover
  triggering, sample sizes, statistics, models or leakage.
- Anthropic, [`skill-creator`][skill-creator] (no licence confirmed for the skill; ideas cited).
  Runs each case as two subagents; tests triggering with `claude -p` and `stream-json`, 20 queries
  (8 to 10 each way), 3 runs per query, a 40% holdout, and selection by holdout score. Its execution
  is specific to Claude Code; its file formats and grader prompts are portable.
- Anthropic, [_Test plugins with evals_][plugin-evals], read on 2026-12-28. `claude plugin eval`
  runs each case with and without a plugin, three times per arm by default, in a temporary home
  directory that leaves out personal and project configuration, and grades by mechanical checks or a
  judge model. It can report whether a skill was invoked. It takes a plugin, not a bare skill
  directory, and reports score differences without a significance test. It needs Claude Code 2.1.269
  or later.
- Langfuse, [_How to evaluate an agent skill_][langfuse], 2026-12-01. Test routing before quality,
  "Everything else is noise if the skill never gets loaded"; per-constraint checks; cost on passing
  runs only; rerun the baseline when models change; strong models "often recover from broken
  instructions", hiding faults.
- Philipp Schmid, [_Practical guide to evaluating and testing agent skills_][schmid], 2026-03-04. 3
  to 5 trials per case; isolate each run; grade outcomes; test across harnesses; the description
  alone fixed 5 of 7 failures in its example.
- OpenHands, [_How to evaluate agent skills_][openhands], 2026-03-18. 10 runs per condition over 5
  models; effects are "task-dependent and model-dependent", and one model regressed with the skill.
- Evan Miller, [_Adding error bars to evals_][miller], arXiv:2411.00640. Standard errors from the
  Central Limit Theorem; clustered standard errors for related questions, over three times the naive
  ones on popular evaluations; paired per-question differences when comparing two models.
- Research on large language model (LLM) judges ([Spiliopoulou et al.][self-bias], [Who judges
  matters][family-bias]) finds judges favour their own and their family's outputs in some settings
  and not others; the safe default is a judge from another family, or several, checked against human
  scores.
- Li et al., [SkillsBench][skillsbench], arXiv:2602.12670, seen through its abstract and listings.
  Curated skills added 16.2 points on average, self-generated ones nothing; a small model with
  skills beat a large one without; focused skills beat exhaustive ones. A single benchmark, not peer
  reviewed at the time of listing.
- doc-kit v0.16.0, research note 0009 and `run-the-agent-evals.md`: 3 sessions to see a flip, 15 per
  arm with Fisher's exact test to compare rates, 6 to 8 per arm once suggesting an effect 15 showed
  was absent; a control per behaviour; good and bad stub agents per scenario run in CI; most
  scenarios near the ceiling, so weaker models show effects; regular-expression grading of reports
  is brittle and every log is read.
- This repository's research notes 0003 and 0004: cross-run reads through a shared parent directory
  and eval-named paths in 6 of 18 runs, none after opaque per-run directories; a grading key inside
  the skill directory read in 9 of 12 `agy` runs; provider quota failures excluded and rerun.

Where sources disagree on numbers, the local figures win for trial counts, because they come with a
significance test and were checked against runs, and the published figures win for task counts,
because the local suites are small. No published source gives a statistical basis for its trial
count.

## Dead ends

- `codex4claude`, found by search, returned 404.
- `skill-creator`'s aggregation script reads `eval-*/<config>/run-N/grading.json`, while its own
  instructions lay results out without a `run-N` level and with descriptive directory names; used as
  documented, the script may find no runs.
- Secondary sources disagree on how many times `claude plugin eval` runs each case. Its official
  page says three times per arm.
- Of the published skill-evaluation guides, only the `claude plugin eval` page addresses leakage: it
  hides the case definitions from the agent. Leakage between runs, graders and answer keys caused
  the largest invalidations in the local runs.

## Open questions

- The `codex exec` flags above were not run here; they need checking against the installed version
  before they go into a reference file.
- Whether the runner script earns its maintenance, which a first version used by both the
  collaboration and evaluation skills would show.

[tob]:
  https://github.com/trailofbits/skills/tree/149d7b21f4067765b82e67029730b42d228ef4b4/plugins/second-opinion/skills/second-opinion
[codex-delegate]:
  https://github.com/WenyuChiou/codex-delegate/tree/5b3d10112237e64716a685ec07170cb951e26c2d/skills/codex-delegate
[herdr-peer-review]:
  https://github.com/Elio2000/herdr-peer-review/blob/469246279710563caaf59ec114e4eb483db370b2/SKILL.md
[agent-mux]: https://github.com/maxto/agent-mux/tree/afd0f3c1718e9674ef262b2db482a649dc8000e2
[anthropic-evals]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[agentskills-evals]: https://agentskills.io/skill-creation/evaluating-skills
[skill-creator]:
  https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator
[plugin-evals]: https://code.claude.com/docs/en/plugin-evals
[langfuse]: https://langfuse.com/blog/2026-12-01-how-to-evaluate-an-agent-skill
[schmid]: https://www.philschmid.de/testing-skills
[openhands]: https://openhands.dev/blog/evaluating-agent-skills
[miller]: https://arxiv.org/abs/2411.00640
[self-bias]: https://arxiv.org/abs/2508.06709
[family-bias]: https://arxiv.org/pdf/2609.17857
[skillsbench]: https://arxiv.org/abs/2602.12670
