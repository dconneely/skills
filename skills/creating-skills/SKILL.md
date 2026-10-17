---
name: creating-skills
description: Create or scaffold a new agent skill directory with valid frontmatter, clear discovery description, required files, and optional resources. Use when asked to create a new skill or bootstrap skill documentation.
allowed-tools: shell Bash
---

# creating-skills

Create a new agent skill skeleton that follows the current skill authoring guidelines.

## When to Use This Skill

- User asks to create a new skill from scratch.
- User asks to scaffold a publish-ready skill directory.
- User asks to rewrite an existing skill to meet current standards.
- User asks to split large skill detail into `references/`.

## Prerequisites

- Access to the target skills directory.
- A chosen skill name and short discovery description.

## Core Capabilities

1. Create a new skill directory with `SKILL.md`.
2. Add the required baseline file `cspell.json` and, optionally, a supported licence file.
3. Add `.markdownlint.json` only when the skill needs custom markdownlint rules; otherwise rely on
   the shared review config.
4. Write `name`/`description` frontmatter and structure sections for discovery and reliable use.
5. Place files in the expected directories (`scripts/`, `references/`, `assets/`, `templates/`).
6. Add optional files only when justified (`README.md`, `config.sh`, `templates/config.template.sh`,
   `test_skill.sh`).

## Step-by-Step Workflows

### Creating a New Skill Scaffold

1. Create `skills/<name>/` with `SKILL.md` frontmatter (`name`, `description`).
2. Add `cspell.json` and, optionally, a supported licence file (prefer `LICENCE` with MIT text).
3. Add `.markdownlint.json` only when custom markdownlint rules are needed.
4. Add `scripts/`, `references/`, `assets/`, and `templates/` only when each has a clear purpose.
5. If runtime config is needed, add `config.sh` and `templates/config.template.sh`.
6. Run `reviewing-skills` against the new skill and fix findings.
7. If behavioural evaluation is useful, agree a small test set with the user. See
   [evaluation examples](references/evaluation-examples.md); do not start agent runs automatically.

### Applying Quality Rules

1. Follow the linked agent-skills instructions as the baseline, plus the stricter rules below.
2. A licence file is optional. If provided, use a filename from this allowed set: `LICENCE`,
   `LICENSE`, `LICENCE.txt`, `LICENSE.txt`, `LICENCE.md`, `LICENSE.md`, `LICENCE.html`,
   `LICENSE.html`.
3. Prefer `LICENCE` as the filename and MIT licence text.
4. Ensure the directory name matches frontmatter `name`. Name skills in gerund form (verb + -ing,
   for example `processing-pdfs`), consistently across the collection. Avoid vague or generic names
   (`helper`, `utils`, `documents`) and the reserved words `anthropic` and `claude`.
5. Use title-style headings in `SKILL.md`.
6. Treat CSpell as a quality gate: fix likely typos first, then add only justified domain terms to
   `cspell.json`.
7. Keep shell/Python scripts in `snake_case`; executable scripts in `scripts/`, context docs in
   `references/`, static files in `assets/`, and modifiable starter code in `templates/`.
8. If `config.sh` exists, include `templates/config.template.sh` with blank values, explanatory
   comments, and a note to copy it to `config.sh`.
9. Keep the description specific and keep content factual, concise, and actionable.
10. Mark locally maintained Markdown under `references/` with `ownership: authored` YAML
    frontmatter. Preserve a third-party source's frontmatter (including `sourceURL`) so
    `reviewing-skills` treats it as vendored and does not reformat it.

## Available Tools

- **Command**: none
- **Usage**: follow the checklist and scaffold files with placeholders
- **Example**: create `skills/<skill-name>/` with a valid `SKILL.md`

## Gotchas

- **Do not** put executable tools outside `scripts/`.
- **Do not** put context docs outside `references/`.
- **Do not** treat `templates/` as a dump folder; include only files the AI is expected to modify.
- **Do not** put `config.template.sh` at the skill root; it belongs in `templates/`.
- **Do not** skip running `reviewing-skills` before considering a scaffold complete.

## Troubleshooting

| Issue                                           | Solution                                                                                        |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Skill passes basic lint but fails review checks | Run `reviewing-skills` and fix layout, naming, and policy findings.                             |
| Config template is flagged                      | Ensure `templates/config.template.sh` exists, values are blank, and comments explain variables. |
| Skill content is too large/noisy                | Keep core instructions in `SKILL.md` and move detail to `references/`.                          |

## References

The agent-skills instructions are the baseline reference for structure and layout. The other files
are background-only and should be read only when the topic applies.

- [Agent skills instructions][instructions] — baseline skill structure and layout rules.
- [Best practices][practices] — background guidance for shaping a skill from real domain knowledge
  or deciding what to include in `SKILL.md`.
- [Evaluating skill output quality][evaluation] — background guidance when you want a structured
  loop for testing and improving a skill.
- [Optimising skill descriptions][descriptions] — background guidance when a skill is not triggering
  reliably or is triggering too broadly.
- [Using scripts in skills][scripts] — background guidance when a skill needs bundled scripts,
  one-off commands, or guidance on script interfaces.
- [Evaluation examples](references/evaluation-examples.md) — optional starting points for testing
  triggering, output quality and boundaries; not a mandatory scaffold component.

[instructions]:
  https://github.com/github/awesome-copilot/blob/30472ecf0fe34cc561df958c08501ecc5ca80ea4/instructions/agent-skills.instructions.md
[practices]:
  https://github.com/agentskills/agentskills/blob/38a2ff82958afee88dadf4831509e6f7e9d8ef4e/docs/skill-creation/best-practices.mdx
[evaluation]:
  https://github.com/agentskills/agentskills/blob/38a2ff82958afee88dadf4831509e6f7e9d8ef4e/docs/skill-creation/evaluating-skills.mdx
[descriptions]:
  https://github.com/agentskills/agentskills/blob/38a2ff82958afee88dadf4831509e6f7e9d8ef4e/docs/skill-creation/optimizing-descriptions.mdx
[scripts]:
  https://github.com/agentskills/agentskills/blob/38a2ff82958afee88dadf4831509e6f7e9d8ef4e/docs/skill-creation/using-scripts.mdx
