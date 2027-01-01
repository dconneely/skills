---
name: authoring-skills
description: >-
  Create, restructure and review agent skill directories (a SKILL.md with optional scripts and
  references) against the Agent Skills specification and this collection's rules. Load it before any
  change to a skill or a SKILL.md, however small, such as creating one from a process, checklist or
  document, checking its frontmatter, adding a script or reference, moving detail out of SKILL.md,
  or reviewing one before publishing. Not for AGENTS.md or other instruction files, or for testing
  whether a skill triggers or improves output (invoke evaluate-agent-instructions).
---

# Authoring Skills

Create and review skills against the rules below, which add to the [Agent Skills
specification][specification]. `scripts/review_skill.sh` checks the mechanical ones, and
`scripts/test_skill.sh` runs it on this skill.

## Collection Rules

### Naming

- The directory name matches the frontmatter `name`.
- Use a gerund (verb + -ing, for example `processing-pdfs`) for model-selectable skills, and an
  imperative (for example `update-gradle-dependencies`) for skills restricted to explicit
  invocation. No vague names (`helper`, `utils`, `documents`), and no reserved words `anthropic` or
  `claude`.
- `snake_case` for shell and Python scripts.
- Title-style headings in `SKILL.md` (for example, `## Creating a Skill`).

### Files and Layout

- Executable scripts belong in `scripts/`, context documentation in `references/`, static files used
  as-is in `assets/`, and starter code or scaffolds the agent should modify in `templates/`. Add
  each directory, and any `README.md`, only when it has a clear purpose.
- No spelling dictionary or Markdown linter configuration: the repository's own covers every skill.
- Explicit-only skills have `disable-model-invocation: true` in `SKILL.md`, and `agents/openai.yaml`
  with `policy.allow_implicit_invocation: false` for Codex.
- Use no other frontmatter field outside the specification, such as Claude Code's `when_to_use`,
  `paths`, `context`, `user-invocable` or `hooks`: only some agents read them, and uploads to
  claude.ai refuse them.
- If `config.sh` exists, require `templates/config.template.sh` with blank values, a comment for
  each variable, and a note to copy it to `config.sh`. No `config.template.sh` at the skill root.

### Provenance

- A skill written for this collection carries no licence file: the collection's root `LICENCE`
  covers it.
- A skill that copies or adapts another project's material keeps its sources' terms in a file named
  `LICENCE`. It says so in `SKILL.md`: the `license` field, and under `metadata` either `sourceURL`
  (a copy) or `adaptedFrom` (an adaptation), pinned to a commit, then `copyright` and `modified`.
- Each copied or adapted Markdown file under `references/` also says so itself, so that it keeps its
  terms wherever it is copied next. Add frontmatter above its text with the same keys: `license`,
  and `sourceURL` or `adaptedFrom`, `copyright` and `modified`. Do this even where the request is to
  bundle the file as it is: that is about the text, which you leave alone and do not reformat.
- An authored file under `references/` has `ownership: authored` in its frontmatter. One without
  frontmatter is unclassified: ask the user which it is.
- Copy a bundled file with a command. Retyped files have come back changed and been reported as
  unchanged. If the command is refused, say that the file was retyped, and compare the two.

### Content

- Write the description and body as [writing guidance](references/writing-guidance.md) describes.
- Fix a spelling finding rather than exempt it, unless the word is quoted text or an identifier.
- Do not present the `commit` or `push` Git commands as automatic workflow steps.

## Creating a Skill

1. Check that no skill in the collection already covers the request or claims its triggers.
   Otherwise extend that skill.
2. Copy `templates/skill.template.md` to `skills/<name>/SKILL.md` and fill it in. Done when no
   placeholder or template comment remains.
3. Review the new skill with the steps below and fix the findings. Done when `review_skill.sh` and
   the linters pass and no P0 or P1 finding is left.
4. Offer a behavioural evaluation if one would be useful. If the user wants it, ask them to invoke
   `/evaluate-agent-instructions`, or their agent's equivalent explicit skill invocation. Start no
   agent runs without their agreement.

## Reviewing a Skill

1. Run `sh scripts/review_skill.sh <skill-directory>`. To find private markers as well, copy
   `templates/config.template.sh` to a local file, fill it in, and pass its path through
   `SKILL_REVIEW_CONFIG`. Never publish the filled-in copy.
2. Lint the skill with the repository's hooks or linters. Where the repository has none, lint its
   authored Markdown with the `writing-documentation` skill's fallback, its shell scripts with
   ShellCheck and its Python scripts with Ruff. Ask the user before installing either.
3. Read every file in the skill, scripts included, against the collection rules and the writing
   guidance. Look also for private data, secrets, and anything that the description does not say the
   skill does, above all sending data elsewhere and writing to agent instructions, settings or
   hooks, which outlasts the skill.
4. Report the findings, most severe first, in the shape below. List each check that could not be
   run, and why. Then stop and wait for the user's approval before changing files.
5. If asked to fix, make targeted edits and run steps 1 and 2 again. When shortening a skill, keep
   its unique rules and edge cases.

Severities:

- **P0**: an agent following the skill will fail or cause harm.
- **P1**: the skill works but wastes context, hides a constraint, triggers unreliably, or produces
  output that is hard to use.
- **P2**: wording, naming or organisation that slows reading without changing behaviour.

```text
P1 - <short title>
File: <path>:<line>
Why it matters: <what goes wrong when an agent follows the skill>
Evidence: <quoted text, command output, or the missing resource>
Fix: <the smallest change, in the file that owns the rule>
Check: <how to confirm the fix, such as a re-run of review_skill.sh>
```

Leave out what is only theoretical, and put what needs the user's confirmation under "Needs
verification". These are not findings:

- a public technical term, or a skills directory such as `~/.agents` or `~/.claude` named in a
  comparison of supported locations;
- a commit ID in a pinned source URL, or the author's name in a third party's licence;
- a description of an attack in a security skill, unless it would act against the agent or the user.

The severities and the finding shape follow the ideas of Qoder's [skill-review][qoder] (MIT); no
text is copied.

[specification]: https://agentskills.io/specification
[qoder]:
  https://github.com/QoderAI/better-harness/blob/5a8b66ccc6da808a47c9ef71e407612473468b49/.agents/skills/skill-review/SKILL.md
