# Skills

Agent skills for coding agents such as Claude Code, Copilot CLI and Antigravity CLI: instructions
each agent loads when a task matches, with scripts and references where a skill needs them. Each
follows the [Agent Skills](https://agentskills.io) format, so one copy serves every agent.

The skills are one developer's working set, not a catalogue for a single domain: documentation and
commit messages, Java with Gradle and Spring Boot, GitHub Actions, security design, backlog
refinement, and running, working with and evaluating other agents.

| Skill                                     | What it does                                                                                                                                                |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `authoring-skills`                        | Creates, restructures and reviews skill directories against the Agent Skills specification and this collection's rules                                      |
| `collaborating-with-other-agents`         | Works with a second agent as a reviewer or a delegate, over a terminal pane or a fresh CLI run, treating its output as untrusted                            |
| `evaluate-agent-instructions`             | Explicit command to design, conduct and interpret behavioural evaluations of skills, instruction files and templates                                        |
| `formatting-markdown`                     | Formats and lints Markdown to the repository's conventions, with fallback defaults where it has none                                                        |
| `refining-backlog-items`                  | Drafts, reviews and splits backlog items into outcome-based user stories and developer tasks                                                                |
| `review-pr-with-agents`                   | Explicit command to pre-review PRs with single-agent passes or independent reviewers and consolidation                                                      |
| `running-agent-clis`                      | Runs agent CLI processes, configures permissions and settings, and investigates harness-specific native-delegation mechanics                                |
| `securing-by-design`                      | Threat-models a system, feature or design and turns the result into layered controls, requirements and an action plan                                       |
| `securing-github-actions`                 | Authors, reviews and hardens GitHub Actions workflows, reusable workflows and composite actions                                                             |
| `testing-spring-boot`                     | Chooses Spring Boot test slices and Boot 4 / Framework 7 test APIs, and states what each test proves                                                        |
| `updating-gradle-and-github-dependencies` | Updates a Gradle build's dependencies, plugins, wrapper and overrides, and a repository's pinned GitHub Actions                                             |
| `writing-documentation`                   | Drafts, updates and reviews technical documentation, decision records, reports and guides                                                                   |
| `writing-commit-messages`                 | Drafts a commit message from staged, local or branch changes in a set Conventional Commits shape, unless agent instructions or validation require otherwise |

## Install

Clone the repository and run `sh install.sh` (`-n` previews). It links every skill into
`~/.agents/skills/`, which Copilot CLI reads, and into Claude Code's and Antigravity CLI's skills
folders when `claude` or `agy` is on `PATH`. It runs on macOS, Linux and Windows (MSYS2 or Git Bash,
with Developer Mode on for symbolic links). Re-run it after pulling, or after moving the clone.
Re-run it after a skill is renamed to replace the old link.

Anything already in the way is moved to a `skills.bak` folder beside its skills folder. To roll a
skill back, delete its link and move the folder back. Some skills' scripts need Python 3.9 or later;
each `SKILL.md` says which.

## Documentation

See [`DOC-MAP.md`](DOC-MAP.md) for what each document is for and where a given fact belongs.

## Licence

MIT; see [`LICENCE`](LICENCE). Skills adapted from others carry their own `LICENCE` instead, naming
their sources and terms.
