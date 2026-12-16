---
name: authoring-skills
description: >-
  Create, restructure and review agent skill directories (a SKILL.md with optional scripts and
  references) against the Agent Skills specification and this collection's rules. Load it before any
  change to a skill or a SKILL.md, however small, such as creating one from a process, checklist or
  document, checking its frontmatter, adding a script or reference, moving detail out of SKILL.md,
  or reviewing one before publishing. Not for AGENTS.md or other instruction files, or for testing
  whether a skill triggers or improves output (invoke evaluate-agent-instructions).
allowed-tools: shell Bash PowerShell
---

# Authoring Skills

Create skills that follow the collection rules below, and review skills against the same rules in
report-first mode. One set of rules serves both, so a skill created here passes its own review.

## When to Use This Skill

- User asks to create a new skill, or to scaffold a publish-ready skill directory.
- User asks to rewrite an existing skill to meet current standards, or to split large skill detail
  into `references/`.
- User asks to lint, review or check a skill directory, or whether a skill is ready to publish.

## Prerequisites

- Access to the target skills directory.
- Optional: `typos` for spelling checks.
- Private marker checks: set `INTERNAL_MARKERS_REGEX` in the environment or copy
  `templates/config.template.sh` to a local file and pass its path through `SKILL_REVIEW_CONFIG`.
  Never publish populated local configuration.

## Collection Rules

Follow the linked agent-skills instructions as the baseline, plus these stricter rules.
`scripts/review_skill.sh` checks the mechanical ones.

### Naming

- The directory name matches the frontmatter `name`.
- Use a gerund (verb + -ing, for example `processing-pdfs`) for model-selectable skills, and an
  imperative (for example `review-pr-with-agents`) for skills restricted to explicit invocation with
  `disable-model-invocation: true`. No vague or generic names (`helper`, `utils`, `documents`), and
  no reserved words `anthropic` or `claude`. Anthropic's [skill authoring best practices][naming]
  recommend gerunds without requiring them.
- `snake_case` for shell and Python scripts.
- Title-style headings in `SKILL.md` (for example, `## When to Use This Skill`).

### Files and Layout

- Required file: `SKILL.md`.
- No spelling dictionary: the repository's `typos` configuration holds any exception, so a skill
  installs nothing it never reads.
- Executable scripts belong in `scripts/`, context documentation in `references/`, static files used
  as-is in `assets/`, and starter code or scaffolds the agent should modify in `templates/`. Add
  each directory only when it has a clear purpose; `templates/` is not a dump folder.
- No Markdown linter configuration: the collection's Markdown linting covers every skill, and a
  skill's own `.markdownlint.json` would replace those rules rather than add to them.
- Optional files only when justified: `README.md`, `config.sh`, `templates/config.template.sh`,
  `scripts/test_skill.sh`.
- Explicit-only skills include `agents/openai.yaml` with `policy.allow_implicit_invocation: false`
  for Codex, as well as `disable-model-invocation: true` in `SKILL.md` for hosts that support it.
- If `config.sh` exists, require `templates/config.template.sh` with blank values, a comment for
  each variable, and a note to copy it to `config.sh`. No `config.template.sh` at the skill root.

### Licence

- A skill written for this collection carries no licence file: the collection's root `LICENCE`
  covers it.
- A skill that copies or adapts another project's material keeps a licence file holding its sources'
  terms. Name it one of: `LICENCE`, `LICENSE`, `LICENCE.txt`, `LICENSE.txt`, `LICENCE.md`,
  `LICENSE.md`, `LICENCE.html`, `LICENSE.html`, preferring `LICENCE`.
- A skill that copies or adapts another project's material says so in `SKILL.md`: the `license`
  field, and under `metadata` either `sourceURL` (a copy) or `adaptedFrom` (an adaptation), pinned
  to a commit, then `copyright` and `modified`. A vendored reference carries the same keys in its
  own frontmatter.

### Markdown Ownership

- `SKILL.md` and `README.md` are authored.
- `ownership: authored` frontmatter marks an authored reference. Add it to locally maintained
  Markdown under `references/`.
- Other Markdown with YAML frontmatter is vendored: preserve a third-party source's frontmatter
  (including `sourceURL`) and do not reformat the file.
- A reference without frontmatter is unclassified until the user says which it is.

### Content

- Write the description and body as [writing guidance](references/writing-guidance.md) describes:
  triggers without a summary of the steps, steps that end on checkable conditions, and only what the
  agent would not do or know without the skill.
- Fix a spelling finding rather than exempt it, unless the word is quoted text or an identifier.
- Do not present the `commit` or `push` Git commands as automatic workflow steps.

## Creating a Skill

1. Check that no skill in the collection already covers the request or claims its triggers. Done
   when the new skill's cases are distinct from every existing description; otherwise extend the
   existing skill.
2. Copy `templates/skill.template.md` to `skills/<name>/SKILL.md` and fill it in, following
   [writing guidance](references/writing-guidance.md). Done when no placeholder or template comment
   remains.
3. Add a licence file only if the skill copies or adapts another project's material.
4. Add `scripts/`, `references/`, `assets/`, `templates/` or `config.sh` only as the
   [collection rules](#files-and-layout) allow.
5. Review the new skill with the steps below and fix the findings. Done when `review_skill.sh` and
   the linters pass and the review checklist raises no P0 or P1 finding.
6. If behavioural evaluation is useful, offer it. If the user wants to plan or run one, ask them to
   invoke `/evaluate-agent-instructions`, or their agent's equivalent explicit skill invocation.
   Done when the user has answered; start no agent runs without their agreement.

## Reviewing a Skill

1. Run `sh scripts/review_skill.sh <skill-directory>`.
2. Lint the skill with the repository's hooks or linters. Where the repository has none, lint its
   authored Markdown with the `formatting-markdown` skill's fallback, its shell scripts with
   ShellCheck and its Python scripts with Ruff.
3. Note the failures and warnings from both steps.
4. Classify Markdown ownership before applying style findings. For a reference without frontmatter,
   show its path and a concise content hint, then ask whether it is authored or vendored. If the
   user confirms it is authored, add `ownership: authored` frontmatter before linting it.
5. Apply the collection rules above and every section of the
   [review checklist](references/review-checklist.md).
6. Report the findings in the checklist's shape, most severe first, then stop and wait for user
   approval before changing files.
7. If asked to fix, apply targeted edits and re-run `review_skill.sh` and the linters. Done when
   they pass and each fixed finding's check succeeds.

## Gotchas

- **Report-first only**: do not edit files during the first review pass.
- **Do not over-compress skills**: shortening docs must preserve unique rules, edge cases, and
  operational guidance.
- **Do not treat public technical terms as sensitive** unless they expose private internal detail.
- **Allow installation-location comparison examples** when they compare supported directories such
  as `~/.agents`, `~/.claude`, `~/.copilot`, and `~/.gemini`.

## Troubleshooting

| Issue                                    | Solution                                                                                 |
| ---------------------------------------- | ---------------------------------------------------------------------------------------- |
| No hooks, and ShellCheck or Ruff missing | Report it, and ask the user before installing either                                     |
| `typos` not found                        | Treat as optional and continue baseline review                                           |
| Review output is noisy                   | Prioritise failed checks, then high-confidence manual findings                           |
| Config template is flagged               | Check `templates/config.template.sh` exists, values are blank, and comments explain each |

## Available Tools

### review_skill

Run automated review checks for one skill directory.

- **Command**: `sh <SKILL_DIR>/scripts/review_skill.sh`
- **Usage**: `sh review_skill.sh <skill-directory>`
- **Example**: `sh review_skill.sh <TARGET_SKILL_DIR>`
- **Checks**: frontmatter fields and limits, spelling, executable scripts, layout, broken links and
  unclosed code fences, unreferenced bundled files, symbolic links out of the skill, load-time
  commands, collectable test files, and heuristic scans for private data. A pass does not replace
  the manual checklist.

## References

The agent-skills instructions are the baseline for structure and layout. Read the others only when
their topic applies.

- [Agent skills instructions][instructions] - baseline skill structure and layout rules.
- [Writing guidance](references/writing-guidance.md) - when writing or reviewing a description,
  steps, or what a skill should include.
- [Review checklist](references/review-checklist.md) - every review: private data, secrets, safety,
  the skill as a contract, and how to report findings.
- [Best practices][practices] - shaping a skill from real domain knowledge, or deciding what to
  include in `SKILL.md`.
- [Optimising skill descriptions][descriptions] - when a skill triggers unreliably or too broadly.
- [Using scripts in skills][scripts] - bundled scripts, one-off commands and script interfaces.

[instructions]:
  https://github.com/github/awesome-copilot/blob/30472ecf0fe34cc561df958c08501ecc5ca80ea4/instructions/agent-skills.instructions.md
[naming]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[practices]:
  https://github.com/agentskills/agentskills/blob/38a2ff82958afee88dadf4831509e6f7e9d8ef4e/docs/skill-creation/best-practices.mdx
[descriptions]:
  https://github.com/agentskills/agentskills/blob/38a2ff82958afee88dadf4831509e6f7e9d8ef4e/docs/skill-creation/optimizing-descriptions.mdx
[scripts]:
  https://github.com/agentskills/agentskills/blob/38a2ff82958afee88dadf4831509e6f7e9d8ef4e/docs/skill-creation/using-scripts.mdx
