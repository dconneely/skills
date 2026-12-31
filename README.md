# Skills

Agent skills for coding agents such as Claude Code, Copilot CLI and Antigravity CLI: instructions
each agent loads when a task matches, with scripts and references where a skill needs them. Each
follows the [Agent Skills](https://agentskills.io) format, so one copy serves every agent.

The skills are one developer's working set, not a catalogue for a single domain: documentation and
commit messages, Java with Gradle and Spring Boot, GitHub Actions, security design, backlog
refinement, publishing repositories, and running, working with and evaluating other agents.

| Skill                           | What it does                                                                                                                                                |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `authoring-skills`              | Creates, restructures and reviews skill directories against the Agent Skills specification and this collection's rules                                      |
| `collaborate-with-other-agents` | Explicit command to work with a second agent as a reviewer or a delegate, over a terminal pane or a fresh CLI run, treating its output as untrusted         |
| `commit`                        | Explicit command to commit local changes, with unrelated ones in separate commits, keeping hooks on and never pushing                                       |
| `evaluate-agent-instructions`   | Explicit command to design, conduct and interpret behavioural evaluations of skills, instruction files and templates                                        |
| `publish-to-github`             | Explicit command to publish a repository on GitHub, warning first if a review finds private data, with standard hooks, Dependabot and secure settings       |
| `push`                          | Explicit command to push the current branch, warning first if a review of its commits finds private data, then check CI and new alerts                      |
| `refining-backlog-items`        | Drafts, reviews and splits backlog items into outcome-based user stories and developer tasks                                                                |
| `review-pr-with-agents`         | Explicit command to pre-review PRs with single-agent passes or independent reviewers and consolidation                                                      |
| `reviewing-for-disclosure`      | Reviews a repository, or the commits about to be pushed, for private data and other regrettable content, and changes nothing                                |
| `running-agent-clis`            | Runs agent CLI processes, configures their permissions, sandboxes and settings, and records undocumented behaviour                                          |
| `securing-github-actions`       | Authors, reviews, hardens and updates GitHub Actions workflows, reusable workflows, composite actions and their pinned actions                              |
| `testing-spring-boot`           | Chooses Spring Boot test slices and Boot 4 / Framework 7 test APIs, and states what each test proves                                                        |
| `threat-model`                  | Explicit command to threat-model a system, feature or design and turn the result into layered controls, requirements and an action plan                     |
| `update-gradle-dependencies`    | Explicit command to update a Gradle build's dependencies, plugins, wrapper and overrides                                                                    |
| `writing-documentation`         | Drafts, updates and reviews technical documentation, reports and guides, and formats Markdown                                                               |
| `writing-commit-messages`       | Drafts a commit message from staged, local or branch changes in a set Conventional Commits shape, unless agent instructions or validation require otherwise |

## Install

Install every skill, because some use others. `collaborate-with-other-agents` can also use the
`herdr` skill, which is optional and not included here.

### Without a clone

With Node.js 22.20 or later, the [skills CLI](https://github.com/vercel-labs/skills) asks which
skills and agents to install for:

```sh
npx skills add dconneely/skills -g
```

It sends telemetry unless `DISABLE_TELEMETRY=1` is set. Alternatively, GitHub CLI 2.90.0 or later
has [`gh skill`](https://cli.github.com/manual/gh_skill_install), in preview, which copies the
skills for one agent at a time:

```sh
gh skill install dconneely/skills --all --agent claude-code --scope user
```

Update with `npx skills update -g` or `gh skill update --all`. Do not use either installer where
`install.sh` has linked the skills: it could write through a link into the clone.

### From a clone

This keeps the installed skills in step with the clone. Clone the repository and run `sh install.sh`
(`-n` previews). It links every skill into `~/.agents/skills/`, which Copilot CLI and Antigravity
CLI read, and into Claude Code's skills folder when `claude` is on `PATH`. It runs on macOS, Linux
and Windows (MSYS2 or Git Bash, with Developer Mode on for symbolic links). Re-run it after pulling,
or after moving the clone. Re-run it after a skill is renamed to replace the old link.

Anything already in the way is moved to a `skills.bak` folder beside its skills folder. To roll a
skill back, delete its link and move the folder back. Some skills' scripts need Python 3.9 or later;
each `SKILL.md` says which.

## Documentation

See [`DOC-MAP.md`](DOC-MAP.md) for what each document is for and where a given fact belongs.

## Licence

MIT; see [`LICENCE`](LICENCE). Skills adapted from others carry their own `LICENCE` instead, naming
their sources and terms.
