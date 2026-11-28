# Skills

Agent skills for coding agents such as Claude Code, Copilot CLI and Antigravity CLI: instructions
each agent loads when a task matches, with scripts and references where a skill needs them. Each
follows the [Agent Skills](https://agentskills.io) format, so one copy serves every agent.

| Skill                                     | What it does                                                                                                                      |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `authoring-skills`                        | Creates, restructures and reviews skill directories against the Agent Skills specification and this collection's rules            |
| `configuring-agent-harnesses`             | Configures an agent CLI's permission rules, sandbox and settings from behaviour its documentation omits                           |
| `formatting-markdown`                     | Formats and lints Markdown to the repository's conventions, with fallback defaults where it has none                              |
| `refining-backlog-items`                  | Drafts, reviews and splits backlog items into outcome-based user stories and developer tasks                                      |
| `securing-by-design`                      | Threat-models a system, feature or design and turns the result into layered controls, requirements and an action plan             |
| `securing-github-actions`                 | Authors, reviews and hardens GitHub Actions workflows, reusable workflows and composite actions                                   |
| `testing-spring-boot`                     | Selects Spring Boot test boundaries and patterns                                                                                  |
| `updating-gradle-and-github-dependencies` | Updates a Gradle build's dependencies, plugins, wrapper and overrides, and a repository's pinned GitHub Actions                   |
| `writing-documentation`                   | Drafts, updates and reviews technical documentation, decision records, reports and guides                                         |
| `writing-git-commit-messages`             | Drafts a commit message from staged, local or branch changes, in Conventional Commits form unless the repository uses another one |
| `writing-ste`                             | Writes, rewrites and reviews technical documents in meaning-first Simplified Technical English                                    |

## Install

There is no installer yet. Link or copy a skill's directory into your agent's skills folder:
`~/.agents/skills/` for Copilot CLI, `~/.claude/skills/` for Claude Code, or
`~/.gemini/antigravity-cli/skills/` for Antigravity CLI. Some skills' scripts need Python 3.9 or
later; each `SKILL.md` says which.

## Documentation

See [`DOC-MAP.md`](DOC-MAP.md) for what each document is for and where a given fact belongs.

## Licence

Skills adapted from others carry their own `LICENCE`, naming their sources and terms. A licence for
the rest is not yet in place.
