---
name: formatting-markdown
description: >-
  Format and lint Markdown (.md) files to the repository's conventions and tools, such as Prettier
  and markdownlint, with fallback defaults where it has none. Use whenever you create, edit, rewrap
  or review a Markdown file, such as a README, CONTRIBUTING.md or a docs page, or fix a markdownlint
  or Prettier complaint, even for a small change. Combine with writing-documentation for prose.
---

# Formatting Markdown

Use this skill for Markdown representation and checks. For substantive drafting or rewriting, also
load `writing-documentation` if available. Do not change the meaning of prose to satisfy formatting
or linting.

## Discover the Project Conventions

1. Read applicable instructions and the target files. Identify the Markdown dialect and renderer.
   Prefer GitHub Flavoured Markdown and CommonMark-compatible constructs where the target permits.
   Done when you can name the dialect and renderer, or have noted that the project does not say.
2. Inspect existing package scripts, hooks, formatter and linter configuration, ignore files and
   documented commands. Check parent directories and configuration overrides affecting the files.
   Done when you know which formatter and linter configuration applies to each target file, or that
   none does.
3. Use repository commands and pinned tool versions. Do not introduce dependencies or configuration
   merely to impose these defaults. Do not bypass ignore rules without understanding why they exist.
   Done when you have chosen the commands, as in [Format Then Check](#format-then-check).
4. If a required tool is missing, report it. Obtain permission before installing tools, downloading
   packages or changing dependency manifests. Do not silently use an unpinned `npx` download. Done
   when every required tool is available, or the user has been told which is missing and has
   answered.

## Format the Source

- Wrap ordinary prose at 100 columns unless the project specifies another width. Keep paragraphs
  intact; a source newline is not a new paragraph.
- Do not force-wrap headings, table rows, fenced code blocks or indivisible links and literal
  tokens. Preserve explicit hard line breaks, code indentation, frontmatter and required renderer
  syntax.
- Use sentence case for ordinary headings unless a template or file convention requires otherwise.
  Skill authoring can require title-style headings in `SKILL.md`.
- Preserve link destinations, anchors, commands, identifiers, quoted text and code. Do not normalise
  punctuation or characters inside literals for style alone.
- Keep heading hierarchy, list indentation, fences and table delimiters valid. Use a language tag on
  a code fence when the content and renderer support it.
- Do not escape or rewrite renderer-specific content blindly, including documentation-site
  directives, embedded templates or Markdown extensions. Follow the target's established syntax.

## Keep It Accessible

markdownlint's default rules already flag skipped heading levels (MD001), a second top-level heading
(MD025), bare URLs (MD034), bold text used as a heading (MD036), images without alt text (MD045) and
generic link text such as "here" (MD059). Where the project's configuration disables any of these,
apply them by hand. Lint cannot judge the rest:

- Write link text that names the destination and makes sense read alone. Do not give the same text
  to links with different destinations.
- Write alt text that says what the image shows, including any text in it, not a file name or
  "image". Use empty alt text only for a decorative image. If you cannot see the image, report that
  its alt text needs the author rather than inventing one.
- Use list syntax for lists, not emoji or symbols as bullets.
- Describe a navigation path in words ("open Settings, then select Preferences"). An icon name or
  symbol can follow in brackets, but not replace the words.

## Format Then Check

Use the repository's formatter command first, then its Markdown linter. Prettier must run first:
markdownlint-cli2 reports long lines but cannot rewrap them. Restrict both to the files in scope
where their interfaces allow it. Do not run a repository-wide write command for a small edit.

Choose the command in this order:

1. **Project hooks.** If `.pre-commit-config.yaml` defines Prettier and markdownlint hooks, run them
   on the files in scope with `prek run --files path/to/document.md`, or `pre-commit run --files`
   where prek is not installed. The hooks carry the project's pinned versions and arguments.
2. **Project configuration without hooks.** Run the tools directly. They find the project's
   `.prettierrc*` and `.markdownlint-cli2.*` files themselves:

   ```sh
   npx --yes prettier@3.10.1 --write path/to/document.md
   npx --yes markdownlint-cli2@0.24.2 path/to/document.md
   ```

   Use the project's pinned versions where it states them; these versions are a starting point. An
   `npx` download needs the user's permission (see "Discover the Project Conventions").

3. **No project configuration.** Point both tools at this skill's fallback configuration, which
   wraps prose at 100 columns and exempts headings, tables and code blocks:

   ```sh
   npx --yes prettier@3.10.1 --config <SKILL_DIR>/assets/prettierrc.json --write path/to/document.md
   npx --yes markdownlint-cli2@0.24.2 --config <SKILL_DIR>/assets/default.markdownlint-cli2.jsonc path/to/document.md
   ```

   Do not copy these files into the project or disable unrelated rules without a request.

Prettier's `printWidth` and markdownlint's MD013 `line_length` must match, or markdownlint flags
lines that Prettier wrapped. A `globs` key in a markdownlint-cli2 configuration adds those files to
every run, so a command naming one file can lint the whole tree; read the configuration before
trusting the file list.

Prettier's width is a formatting target, not an absolute maximum. Inspect the result and use
markdownlint-cli2 to check the applicable line-length policy. A long URL need not be broken to
satisfy a width target. Do not insert semantic line breaks inside code or change a table's data.

Check that the commands actually processed the target files. "Zero files" or an ignored target is
not a successful validation. Report tool failures and unresolved findings, rather than silently
substituting a successful-looking result.

## Inspect the Result

Review the diff for changed content, broken links, altered lists, frontmatter changes and unrelated
formatting. Formatting should not change code, examples or the document's claims. Use existing
rendering or documentation tests when the task affects renderer-specific behaviour. Do not install a
preview stack for a simple prose edit.

Preserve user edits. Revert only your own unintended changes, using targeted edits rather than
destructive Git commands. State any validation limitation accurately.

## References

Consult these only when the relevant syntax or tool behaviour is unclear. The project's renderer,
configuration and pinned tool versions remain authoritative.

- [CommonMark specification](https://spec.commonmark.org/0.31.2/) - Baseline parsing rules for
  ambiguous Markdown; not a specification for every renderer extension.
- [GitHub Flavoured Markdown specification](https://github.github.com/gfm/) - GitHub's extensions,
  including tables, task lists and strikethrough.
- [Prettier options](https://prettier.io/docs/options) - Formatting options, especially print width
  and prose wrapping; print width is a target rather than a hard maximum.
- [markdownlint rules](https://www.npmjs.com/package/markdownlint#rules) - Rule explanations and
  examples. Check the version used by the repository before applying newer rules.
- [Markdown accessibility guidelines][accessibility] - Awesome Copilot's review checklist, the
  source of "Keep It Accessible", with its own sources on link text, alt text and headings.

[accessibility]:
  https://github.com/github/awesome-copilot/blob/f10fdb8b2660ce85c98f220b2f1ca24653768a5c/instructions/markdown-accessibility.instructions.md
