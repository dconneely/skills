# Specification

Requirement keywords - MUST, MUST NOT, SHOULD, SHOULD NOT, MAY - are used as defined in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119). Use them for requirement strength; do not use
them decoratively.

## 1. Scope

What a skill in this repository is, the rules every skill here keeps, and how `install.sh` installs
them. What each skill does is in its own `SKILL.md`, not here.

## 2. Terms

A **skill** is a directory under `skills/` holding a `SKILL.md` and any scripts, references, assets
and templates it uses. An **adapted** skill copies or adapts a third party's material.

## 3. Behaviour

- Each skill MUST follow the [Agent Skills](https://agentskills.io) format, so that one copy serves
  every agent that reads it. A skill that only one agent could use does not belong here.
- A skill's scripts MUST run on Windows, macOS and Linux.
- An adapted skill MUST carry its sources' terms in its own `LICENCE`, and each copied or adapted
  file MUST say where it came from (`AGENTS.md`).

### 3.1 Installation

- `install.sh` links every directory under `skills/` into `~/.agents/skills/`, which Copilot CLI and
  Antigravity CLI read, and into `~/.claude/skills/` when `claude` (or `claude.exe`) is on `PATH`.
  It MUST NOT create an agent's own folder otherwise.
- It MUST NOT destroy anything. A correct link is left alone; anything else in the way is moved to a
  `skills.bak` folder beside the skills folder, never over an earlier backup, since an agent loads
  everything inside its skills folder. A dangling link holds nothing, so it is replaced without a
  backup.
- It removes a dangling link that points into this clone's `skills/`, left by a skill since renamed
  or removed, and a link to one of this clone's skills in `~/.gemini/antigravity-cli/skills/`, which
  earlier versions made. It leaves every other link alone, and the shared links where that folder is
  itself a link to `~/.agents/skills/`.
- `-n` or `--dry-run` previews every change and makes none. Any other argument is refused.
- On Windows it MUST make native symbolic links, not copies; a failed link stops the install.

## 4. Interfaces

Each skill's `SKILL.md` front matter is its interface: its `name` and `description` decide when an
agent loads it. The format is the [Agent Skills specification](https://agentskills.io).

A skill that loads only when invoked explicitly also sets `disable-model-invocation: true`, a field
outside that specification, and carries `agents/openai.yaml` with
`policy.allow_implicit_invocation: false` for Codex. An agent that supports neither MAY still load
it from its description.

## 5. Deliberately unspecified

The wording of a skill's instructions and of its scripts' output MAY change in any release.
