---
name: reviewing-skills
description: 'Review an agent skill directory for structure, naming, content quality, safety, and publish readiness. Use when asked to lint, review, check, or assess a skill before publishing or sharing.'
allowed-tools: shell Bash
---

# reviewing-skills

Review a skill in report-first mode and provide actionable findings without editing files unless
explicitly requested.

## When to Use This Skill

- User asks to lint, review, or check a skill directory.
- User asks whether a skill is ready to publish.
- User asks for a standards-compliance review of `SKILL.md` and related files.

## Prerequisites

- `markdownlint-cli2` in `PATH` (`npm install --global markdownlint-cli2`), or `npx`, through which
  the review runs a pinned version instead.
- `shellcheck` available in `PATH`.
- Optional: `cspell` and `ruff` for additional checks.
- Private marker checks: set `INTERNAL_MARKERS_REGEX` in the environment or copy
  `templates/config.template.sh` to a local file and pass its path through `SKILL_REVIEW_CONFIG`.
  Never publish populated local configuration.

## Step-by-Step Workflows

### Baseline Review Workflow

1. Run `review_skill.sh <skill-directory>`.
2. Report automated failures and warnings.
3. Classify Markdown ownership before applying style findings:
   - `SKILL.md` and `README.md` are authored.
   - `ownership: authored` frontmatter marks an authored reference.
   - Other Markdown with YAML frontmatter is vendored unless explicitly marked authored; do not
     reformat it.
   - For a reference without frontmatter, show its path and a concise content hint, then ask whether
     it is authored or vendored. If the user confirms it is authored, add `ownership: authored`
     frontmatter before linting it.
4. Apply manual checklist findings from this file.
5. Stop and wait for user approval before changing files.
6. If asked to fix, apply targeted edits and re-run `review_skill.sh`.

### Optional Behavioural Evaluation

When asked to assess triggering, reliability or output quality, use
[behavioural evaluation](references/behavioural-evaluation.md). Structural checks alone do not
establish these properties. Agree the test scope before running model-based evaluations; do not
launch agents or contact live services merely to complete a baseline review.

## Gotchas

- **Report-first only**: do not edit files during the first review pass.
- **Do not over-compress skills**: shortening docs must preserve unique rules, edge cases, and
  operational guidance.
- **Avoid default commit/push instructions**: skill docs should not present the `commit` or `push`
  Git commands as automatic workflow steps.
- **Do not treat public technical terms as sensitive** unless they expose private internal detail.
- **Allow installation-location comparison examples** when they compare supported directories such
  as `~/.agents`, `~/.claude`, `~/.copilot`, and `~/.gemini`.

## Troubleshooting

| Issue                         | Solution                                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------------------- |
| `markdownlint-cli2` not found | The review runs a pinned version through `npx`; install it, or `npx`, to avoid the download |
| `shellcheck` not found        | Install `shellcheck` and re-run the review                                                  |
| `cspell` or `ruff` not found  | Treat as optional and continue baseline review                                              |
| Review output is noisy        | Prioritise failed checks, then high-confidence manual findings                              |

## Review Checklist

### PII and private data

- Real names, email addresses, or Atlassian `accountId` values.
- Hardcoded ticket keys with real numbers (replace with `PROJ-XXXX` or `<KEY>`).
- Long numeric IDs that appear to be internal identifiers.
- Internal-only URL paths or identifiers that should stay private.

### Secrets and credentials

- API tokens, passwords, keys, or secrets.
- URLs containing credentials or session tokens.
- Embedded environment variable values.

### Reputational and content quality

- Internal codenames or unreleased names.
- Disparaging or embarrassing wording.
- Pompous or jargon-heavy prose; require straightforward factual language.
- Duplicate SKILL/README content without clear purpose split.
- Wrong or unverified install commands.
- For CSpell findings, fix likely typos first; only add words to `cspell.json` when they are valid
  domain/project terms.
- Use title-style headings in `SKILL.md` (for example, `## When to Use This Skill`) to align with
  the agent-skills guidance.

### Naming and Structure

- Directory name matches `name` in frontmatter.
- Gerund-form name (verb + -ing, for example `processing-pdfs`), consistent with the other skills;
  no vague or generic names, and no reserved words `anthropic` or `claude`.
- `snake_case` for shell/Python scripts.
- Required files: `SKILL.md` and `cspell.json`.
- Optional licence file, named one of: `LICENSE.txt`, `LICENCE.txt`, `LICENSE.html`, `LICENCE.html`,
  `LICENSE.md`, `LICENCE.md`, `LICENSE`, `LICENCE`.
- `.markdownlint.json` is optional: it overrides the rules it names, on top of the shared
  `reviewing-skills/assets/.markdownlint.json`.
- Markdown ownership: lint top-level `SKILL.md`/`README.md` and references with
  `ownership: authored` frontmatter. Treat all other frontmatter-bearing Markdown as vendored and do
  not reformat it. Ask the user to classify frontmatter-free reference Markdown before linting it.
- Executable scripts belong in `scripts/`.
- Context documentation belongs in `references/`.
- Static files used as-is belong in `assets/`.
- Starter code/scaffolds the AI should modify belong in `templates/`.
- If a licence file is provided, the `LICENCE` filename is preferred (for example `LICENCE` or
  `LICENCE.txt`), and MIT licence text is preferred, but other licences are allowed.
- Optional files only when justified: `README.md`, `config.sh`, `templates/config.template.sh`,
  `test_skill.sh`.
- If `config.sh` exists, require `templates/config.template.sh` with blank values and clear
  comments, and no `config.template.sh` at the skill root.

## Available Tools

### review_skill

Run automated review checks for one skill directory.

- **Command**: `<SKILL_DIR>/scripts/review_skill.sh`
- **Usage**: `review_skill.sh <skill-directory>`
- **Example**: `review_skill.sh <TARGET_SKILL_DIR>`
- **Checks**: frontmatter fields and limits, Markdown lint and spelling, ShellCheck and Ruff,
  layout, broken links and unclosed code fences, unreferenced bundled files, symbolic links out of
  the skill, load-time commands, collectable test files, and heuristic scans for private data. A
  pass does not replace the manual checklist.

## References

- [Agent skills instructions][instructions]
- [Behavioural evaluation](references/behavioural-evaluation.md) — test design, evidence and
  interpretation for optional output-quality and triggering reviews.

[instructions]:
  https://github.com/github/awesome-copilot/blob/30472ecf0fe34cc561df958c08501ecc5ca80ea4/instructions/agent-skills.instructions.md
