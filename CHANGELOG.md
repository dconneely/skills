# Changelog

All notable changes to this project are documented here, following
[Keep a Changelog](https://keepachangelog.com) and [Semantic Versioning](https://semver.org).
Entries describe effects users can see, under `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`
or `Security` - never internal refactors.

## [Unreleased]

### Added

- `reviewing-for-disclosure`, a skill that reviews a whole repository, or only the commits about to
  be pushed, for private data and other content the owner would regret showing. It changes nothing,
  never repeats a value it found, and ends with a verdict.

- `commit`, a skill that commits what is staged, or the work in progress, with unrelated changes in
  separate commits and messages from `writing-commit-messages`. It keeps hooks and signing on, adds
  no line naming an agent or model unless asked to, and never pushes. It loads only when invoked
  explicitly, in agents that support that restriction.

- `push`, a skill that has the commits about to leave reviewed by `reviewing-for-disclosure`, pushes
  the current branch, and checks CI and new alerts. If the review finds private data it stops and
  warns, then goes on only if the user says so. Before a push to a public repository it also asks
  once about findings that are a matter of judgement. It never force-pushes. It loads only when
  invoked explicitly, in agents that support that restriction.

- `publish-to-github`, a skill for publishing a Git repository on GitHub, keeping it there privately
  or archiving it. It has the repository reviewed by `reviewing-for-disclosure`, and if that finds
  private data it stops and warns, then goes on only if the user says so. It adds standard hooks,
  Dependabot configuration and `.gitattributes`, and secures the GitHub settings after approval. Its
  script compares a repository's settings with the baseline without changing them; the baseline
  includes always suggesting branch updates, squash and rebase merging without merge commits, logs
  and artefacts kept for at most 30 days, and, on public repositories, auto-merge, no self-hosted
  runners and rulesets that nobody can bypass for the default branch and `v*` tags. A GitHub Pages
  site needs HTTPS and a verified domain. It also lists who and what else has access: collaborators,
  invitations, deploy keys, webhooks and names of secrets. It suggests the shared `dconneely/hooks`
  hooks in place of other Gitleaks, actionlint and link-checking hooks. It can also only audit. It
  loads only when invoked explicitly, in agents that support that restriction.

- `evaluate-agent-instructions`, a skill for behavioural evaluations of skills, agent instruction
  files and templates: cases with controls and stubs, trigger test sets, isolation from answer keys
  and earlier runs, how many runs and which significance test, grading, models and reporting. It
  takes over `authoring-skills`' evaluation reference, and `authoring-skills` no longer loads for
  evaluation requests.

- `collaborate-with-other-agents`, a skill for working with a second agent as a reviewer or a
  delegate, over an attached pane (through `herdr`) or a fresh CLI run per turn (through
  `running-agent-clis`): model-and-repository identities, a brief for delegated tasks, untrusted
  review input, reasoned pushback and a limit of three review rounds. It loads only when invoked
  explicitly, in agents that support that restriction.

- `running-agent-clis` has a runner script, `scripts/run_agent.py`, that starts Claude Code,
  Antigravity CLI or OpenCode from a prompt file with stdin closed, user-level configuration left
  out where the CLI allows it and a time limit that stops the process tree, and saves the log, final
  answer, tool calls, diff, commits and metadata. It can run in a fresh opaque Git workspace.

- The README says how to install the skills without a clone, with `npx skills` or `gh skill`, and
  that Herdr is optional.

### Changed

- `writing-commit-messages` leaves no blank such as "because `<reason>`" when no reason is known;
  one bullet saying what changed is enough.

- `testing-spring-boot` is shorter. It names the package and test starter of each Boot 4.0 test
  slice, and says how to test a service's own security rules in a controller test. It drops general
  advice, such as when to use plain JUnit, and its notes on MockMvcTester, RestTestClient and Spring
  Data JDBC.

- `install.sh` no longer links skills into Antigravity CLI's own folder, because it also reads
  `~/.agents/skills/`. Re-running it removes the links that earlier versions made there.

- **Breaking:** `formatting-markdown` is now part of `writing-documentation`, which also loads for
  formatting and linting Markdown. It keeps the fallback format, the order of tools and the rule
  against downloading one without permission, and drops general Markdown and accessibility advice.
  Re-run `install.sh` to remove the old skill's link, or remove the old copy if you installed
  without a clone.

- **Breaking:** `collaborating-with-other-agents` is now `collaborate-with-other-agents`, and loads
  only when invoked explicitly, in agents that support that restriction, because it can start other
  agents, which cost money. It agrees the agent, model and number of runs before the first one.
  `running-agent-clis` asks the user to invoke it. Re-run `install.sh` to replace the old skill's
  link, or remove the old copy if you installed without a clone.

- **Breaking:** `securing-by-design` is now `threat-model`, and loads only when invoked explicitly,
  in agents that support that restriction, because it found no more weaknesses than the model alone
  at 3 to 8 times the cost. Asked one narrow question, it answers in the reply rather than writing a
  report. Re-run `install.sh` to replace the old skill's link, or remove the old copy if you
  installed without a clone.

- `authoring-skills` gives new advice: a name that works without its description, steps as
  prescriptive as the task is fragile, checkable conditions only where completion could be
  misjudged, when to use a hook or rule instead of a skill, and which text to retest as models
  improve. Its template no longer repeats the description's cases in the body, and `review_skill.sh`
  warns about an authored reference of more than 100 lines without a contents list.

- `running-agent-clis` says to agree the agent, model and number of runs with the user before the
  first run, unless the request or an approved plan already gives them.

- `running-agent-clis` describes only current CLI versions: it drops how older ones behaved, and
  each fact names the latest version it was checked on. Most Antigravity CLI and Claude Code facts
  are re-run on agy 1.6.4 and Claude Code 2.1.358. Corrected: agy reads files outside its workspace
  even without `--dangerously-skip-permissions`, `ls -R` hangs there with the sandbox off, and
  `(?i)` works in its rules.

- `running-agent-clis` no longer covers investigating a harness's own subagents, for which it almost
  never loaded. Its references keep the recorded behaviour of native subagents.

- The Dependabot template in `publish-to-github` ignores `typos` versions from 2 upwards, because
  Dependabot takes tags of other packages in that repository for newer releases of `typos`.

- `authoring-skills` is shorter. It keeps the collection's rules, the review script and its facts
  about agents, and leaves out general advice on reviewing and writing, because an agent did equally
  well without it. Its review checklist is now part of `SKILL.md`. It now says to copy a bundled
  file with a command rather than retype it.

- `collaborate-with-other-agents` is less than half as long. It leaves out general advice on
  checking the other agent's work, because a lead agent followed it without the skill. A file that
  changed unexpectedly is now reported, and put back only if the other agent is known to have
  changed it. It now says which commands a reviewer in a pane needs approved beforehand, and to read
  the pane when no report arrives.

- `evaluate-agent-instructions` says to check the cases' difficulty with a pilot, compare with what
  a user would otherwise have, play a second party with a script, and never count a failed grader
  call as a verdict. `running-agent-clis` records that Claude Code's `/code-review` works in a `-p`
  run, and which allow rule for a script covers its full path.

- `evaluate-agent-instructions` says to record whether the model was shown a skill's name and
  description in a trigger test, since some agents list only names.

- Nine long references that had none start with a contents list, for agents that read only the
  beginning of a file.

- `update-gradle-dependencies` accepts an explicit cooling-off waiver for an identified update, even
  when the user does not repeat its version; major and minor approvals remain separate.

- `authoring-skills` and `writing-commit-messages` no longer pre-approve shell commands through
  `allowed-tools`, which covered every command for the first and every Git command, including
  `git push`, for the second. The agent's own permission settings now decide, so it may prompt more
  often.

- `running-agent-clis`' Antigravity CLI facts are re-run on agy 1.5.32: under
  `--dangerously-skip-permissions`, `read_file` deny rules now refuse file reads, and an allow list
  no longer ends the session or restricts commands, so block with deny rules; a global terminal
  sandbox still applies through `--settings`, and a small recursive listing returns. agy hides
  skills marked `disable-model-invocation: true` from the model and loads them only through a
  `/<skill-name>` prompt.

- `updating-gradle-and-github-dependencies` is now `update-gradle-dependencies`, covers only the
  Gradle build, and loads only when invoked explicitly, in agents that support that restriction.
  Re-run `install.sh` to replace the old skill's link.

- `securing-github-actions` updates pinned actions and reusable workflows, and fixes their
  Dependabot alerts, with the confirmation tables and version rules the Gradle skill used for them.

- `securing-github-actions`' description says to load it before any change to a workflow, however
  small, and for questions about what a workflow exposes, so Claude Code loads it for more workflow
  requests: 43 of 44 runs of tuned requests against 17, and 14 of 16 of held-back requests against
  3, with no near-miss loads in either.

- `authoring-skills` says how a skill that another one calls should finish, so that the agent goes
  back to the calling skill, and `running-agent-clis` records how Claude Code delivers a called
  skill.

- `running-agent-clis` records that a Claude Code `-p` run can write to its auto-memory folder
  outside its approved tools, and can list the user's other sessions with `ListAgents`.

- `testing-spring-boot`, `authoring-skills` and `refining-backlog-items` have descriptions that say
  to load them before the plain tasks in their domains, and name them: a test for a controller or a
  `@MockBean` fix, a change to a skill's frontmatter or scripts, a story or acceptance criteria for
  a feature. In Claude Code with `claude-haiku-5-5`, they loaded in 31, 40 and 44 of 48 should-load
  runs, against 13, 17 and 29 before, with one near-miss load added.

- `running-agent-clis` records that OpenCode's `execute` tool reaches session and worktree tools
  that no `permission` key covers, and that one run created a Git worktree outside its workspace.

- `running-agent-clis` records that OpenCode's `bash` permission patterns match case-insensitively
  and that a deny overrides an earlier allow, with how to deny one option without refusing other
  commands, and where a Claude Code background subagent's report arrives.

- `running-agent-clis` records that a slash-form `-p` prompt is not a user invocation of an
  explicit-only skill in the checked Copilot CLI build.

- `evaluating-agent-instructions` is now `evaluate-agent-instructions`, and loads only when invoked
  explicitly, in agents that support that restriction. Re-run `install.sh` to replace the old
  skill's link.

- `running-agent-clis` includes native-delegation mechanics when they need harness-specific
  investigation, rather than excluding all built-in subagents, and its description points to
  `collaborate-with-other-agents` for the protocol between two agents. Its Copilot CLI reference
  records native task completion, follow-up and permission behaviour; the subprocess runner remains
  separate and does not support `copilot`.

- `writing-documentation` is about a sixth shorter. It drops rules that made no measured difference,
  such as those on inflated words and bold labels, which its checker still flags, and leaves
  procedures to the agent.

- `writing-documentation`'s description says to load it before writing or rewording any
  documentation file, and not for code comments, docstrings, commit messages or chat replies, so
  Claude Code loads it for more documentation requests: 21 of 24 test runs on the requests the
  description was tuned on and 5 of 16 on new ones, against 5 and none with the old description.

- `writing-documentation` does not install software or write outside the repository to verify a
  command a document shows, and removes any file such a check leaves in the repository.

- `running-agent-clis` adds how to find OpenCode's final answer among the text it writes between
  tool calls. Its runner counts an Antigravity CLI run stopped by `--print-timeout` as timed out.

- `evaluate-agent-instructions` says to share nothing writable between runs, such as a linked tool
  install or a package cache, to take each run's CLI version from that run, and to decide before
  running whether an agent that stops to ask the user passes a headless case.

- `writing-git-commit-messages` is now `writing-commit-messages`. Re-run `install.sh` to replace the
  old skill's link.

- `evaluate-agent-instructions` adds three lessons from its first full evaluation. A model grader is
  given everything the run saw that its judgement depends on. Checks are run over a pilot's real
  outputs as well as the stubs. When instructions prescribe a format, the format is checked apart
  from the behaviour before comparing with an arm never told it. Isolation now covers user-level MCP
  servers too.

- `evaluate-agent-instructions` says how to test whether a passage can be cut, and warns against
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

- `running-agent-clis` corrects facts that no longer hold on Antigravity CLI 1.6.6: a `--settings`
  file no longer turns the sandbox off, and naming an explicit-only skill in a prompt makes the
  model read it. It adds that Claude Code's `--add-dir` permits reading only, and how to permit
  writing.

- `refining-backlog-items`' story refinement ends each numbered step on a condition the agent can
  check.

- `testing-spring-boot` is Spring-specific: test slices, Boot 4 and Framework 7 test APIs, and the
  limits of each test's evidence. It drops generic testing advice, rules from one project's
  acceptance suite, and the E2E rules its description already excluded.

- `securing-by-design` and `refining-backlog-items` no longer load text meant for maintainers: the
  list of skills `securing-by-design` adapts is in its `LICENCE` only, and `refining-backlog-items`
  drops its paragraph on copying third-party material. `securing-by-design` names no issue tracker
  when raising actions as issues.

- `writing-documentation` lists a source's claims before a rewrite or summary and checks the result
  against them, gives examples of simpler words that change the meaning, names an actor or a figure
  only where the source does, and keeps a past possibility apart from a general capability.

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

- **Breaking:** `review-pr-with-agents`, because on small changes with planted faults it found about
  as many as Claude Code's `/code-review` at 3 to 5 times the cost. Use `/code-review`, or ask for a
  review in agents without such a command. Re-run `install.sh` to remove the skill's link, or remove
  the copy if you installed without a clone.

- `writing-ste`, which no local session had invoked outside its own maintenance and evaluation. Its
  general meaning-preservation rules are now in `writing-documentation`. Re-run `install.sh` to
  remove its link.

### Fixed

- `running-agent-clis`' runner saves the last answer and cost of a Claude Code run that waited for a
  background subagent, not the first, unfinished ones, and lists an Antigravity CLI command that ran
  twice as two calls.

- `writing-commit-messages`' example `Refs:` trailer, which Git did not recognise as a trailer.
