# Changelog

All notable changes to this project are documented here, following
[Keep a Changelog](https://keepachangelog.com) and [Semantic Versioning](https://semver.org).
Entries describe effects users can see, under `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`
or `Security` - never internal refactors.

## [Unreleased]

### Added

- `reviewing-pr-with-agents`, a portable pre-review skill combining single-agent passes with an
  ensemble of three fresh reviewers using the same request, followed by a separate aggregation task
  and an optional independent audit of rejected or disputed findings. Reviewers use a diff-first,
  evidence-focused workflow; the skill documents published design, instruction sources and
  evaluation limits without claiming to reproduce the hosted prompt or model routing. A Copilot CLI
  adapter uses native review agents; external-process fallbacks use the existing collaboration and
  agent-CLI skills. It replaces the personal `reviewing-pr-before-copilot` skill without claiming a
  measured catch rate.

- `evaluating-agent-instructions`, a skill for behavioural evaluations of skills, agent instruction
  files and templates: cases with controls and stubs, trigger test sets, isolation from answer keys
  and earlier runs, how many runs and which significance test, grading, models and reporting. It
  takes over `authoring-skills`' evaluation reference, and `authoring-skills` no longer loads for
  evaluation requests.

- `collaborating-with-other-agents`, a skill for working with a second agent as a reviewer or a
  delegate, over an attached pane (through `herdr`) or a fresh CLI run per turn (through
  `running-agent-clis`): model-and-repository identities, a brief for delegated tasks, untrusted
  review input, reasoned pushback and a limit of three review rounds.

- `running-agent-clis` has a runner script, `scripts/run_agent.py`, that starts Claude Code,
  Antigravity CLI or OpenCode from a prompt file with stdin closed, user-level configuration left
  out where the CLI allows it and a time limit that stops the process tree, and saves the log, final
  answer, tool calls, diff, commits and metadata. It can run in a fresh opaque Git workspace.

### Changed

- `running-agent-clis` records that a slash-form `-p` prompt is not a user invocation of an
  explicit-only skill in the checked Copilot CLI build.

- `evaluate-agent-instructions` now contains the evaluation method and references itself; planning,
  running and interpreting evaluations all require explicit invocation. It replaces
  `evaluating-agent-instructions`. The explicit-only skills also disable implicit Codex invocation.

- `reviewing-pr-with-agents` is now the explicit `/review-pr-with-agents` command.
  `/evaluate-agent-instructions` runs the evaluation procedure explicitly, while
  `evaluating-agent-instructions` remains available for planning and interpretation. Both commands
  set `disable-model-invocation: true`; re-run `install.sh` to update installed links.

- `running-agent-clis` includes native-delegation mechanics when they need harness-specific
  investigation, rather than excluding all built-in subagents. Its Copilot CLI reference records
  native task completion, follow-up and permission behaviour; the subprocess runner remains separate
  and does not support `copilot`.

- `formatting-markdown`'s description names Prettier, markdownlint, rewrapping, READMEs,
  `CONTRIBUTING.md` and docs pages, so Claude Code loads it for more Markdown requests: 22 of 40
  test runs, against 9 with the old description.

- `writing-documentation`'s description says to load it before writing or rewording any
  documentation file, and not for code comments, docstrings, commit messages or chat replies, so
  Claude Code loads it for more documentation requests: 26 of 40 test runs, against 5 with the old
  description.

- `writing-documentation` does not install software or write outside the repository to verify a
  command a document shows, and removes any file such a check leaves in the repository.

- `running-agent-clis` adds how to find OpenCode's final answer among the text it writes between
  tool calls. Its runner counts an Antigravity CLI run stopped by `--print-timeout` as timed out.

- `evaluating-agent-instructions` says to share nothing writable between runs, such as a linked tool
  install or a package cache, to take each run's CLI version from that run, and to decide before
  running whether an agent that stops to ask the user passes a headless case.

- `writing-git-commit-messages` is now `writing-commit-messages`. Re-run `install.sh` to replace the
  old skill's link.

- `evaluating-agent-instructions` adds three lessons from its first full evaluation. A model grader
  is given everything the run saw that its judgement depends on. Checks are run over a pilot's real
  outputs as well as the stubs. When instructions prescribe a format, the format is checked apart
  from the behaviour before comparing with an arm never told it. Isolation now covers user-level MCP
  servers too.

- `evaluating-agent-instructions` says how to test whether a passage can be cut, and warns against
  editing a script a run is using. `running-agent-clis` adds how many shell-heavy Claude Code runs
  ran cleanly at once on Windows.

- `writing-commit-messages` cites an issue key from the branch name when the rest of the branch name
  describes the change. The old wording led agents never to cite one from a branch name.

- `running-agent-clis` adds that OpenCode loads the user's MCP servers despite `OPENCODE_CONFIG` (an
  empty `XDG_CONFIG_HOME` removes them), and that an Antigravity CLI run whose MCP call is refused
  in headless mode can end with an empty answer and exit status 0.

- `running-agent-clis`' references are re-checked against Claude Code 2.1.337, Antigravity CLI
  1.5.22 and OpenCode 2.3.2. They add how to send agy a prompt too long for a Windows command line,
  Claude Code's `--safe-mode`, OpenCode's JSON log filters and its use of `PWD` over the real
  working directory, and correct facts that changed: agy no longer blocks on open stdin or hangs on
  `ls -a`, and writes to its working directory without `--add-dir`.

- `formatting-markdown`'s convention discovery and `refining-backlog-items`' story refinement end
  each numbered step on a condition the agent can check.

- `testing-spring-boot` is Spring-specific: test slices, Boot 4 and Framework 7 test APIs, and the
  limits of each test's evidence. It drops generic testing advice, rules from one project's
  acceptance suite, and the E2E rules its description already excluded.

- `securing-by-design` and `refining-backlog-items` no longer load text meant for maintainers: the
  list of skills `securing-by-design` adapts is in its `LICENCE` only, and `refining-backlog-items`
  drops its paragraph on copying third-party material. `securing-by-design` names no issue tracker
  when raising actions as issues.

- `writing-documentation` lists a source's claims before a rewrite or summary and checks the result
  against them, gives examples of simpler words that change the meaning, names an actor or a figure
  only where the source does, keeps a past possibility apart from a general capability, and puts one
  instruction in each procedure sentence.

- `configuring-agent-harnesses` is now `running-agent-clis`. As well as configuring a harness's
  permissions and sandbox, it starts an agent CLI non-interactively: prompt from a file, stdin
  closed, model, permissions, user-level configuration, a tool-call log and a time limit that stops
  the whole process tree. It has new references for Claude Code and OpenCode, and Antigravity CLI's
  gains how to run it. Re-run `install.sh` to replace the old skill's link.

- `writing-commit-messages` and `writing-documentation` refer to a commit by what it changed and to
  a release by its tag, not by commit ID, and drop a reference the reader does not need, except
  where the ID is the mechanism (a pinned dependency or a provenance URL).
- `securing-by-design`'s threat-model template records the revision modelled by its release tag or
  commit subject as well as its commit SHA.
- `writing-commit-messages` is about half its former length, in one file with no references folder.
  It uses its own message shape in every repository, departing from it only where the repository's
  agent instructions require an incompatible format or its commit-message validation would reject
  the message, rather than following conventions read from documentation and history. The shape
  fills any gap the instructions' format leaves. It also loads before a commit, names no issue
  tracker, and uses commitlint `config-conventional`'s types, which do not include its former
  `infra` and `spike`.

### Removed

- `writing-ste`, which no local session had invoked outside its own maintenance and evaluation. Its
  general meaning-preservation rules are now in `writing-documentation`. Re-run `install.sh` to
  remove its link.

### Fixed

- The review skill is `review-pr-with-agents`, not `reviewing-pr-with-agents`. The
  `evaluating-agent-instructions` skill is no longer in the collection; use
  `evaluate-agent-instructions` to plan and interpret evaluations.

- `writing-commit-messages`' example `Refs:` trailer, which Git did not recognise as a trailer.
