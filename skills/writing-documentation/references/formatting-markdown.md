---
ownership: authored
---

# Formatting Markdown

The commands for formatting and linting Markdown, and what makes their results misleading. The rules
on downloads and scope are in `SKILL.md`, and apply to every command here.

## Choose the commands

Run Prettier first, then markdownlint: markdownlint-cli2 reports long lines but cannot rewrap them.
Use the first of these that applies:

1. **Project hooks.** If `.pre-commit-config.yaml` defines Prettier and markdownlint hooks, run
   `prek run --files path/to/document.md`, or `pre-commit run --files` where prek is not installed.
   The hooks carry the project's versions and arguments.
2. **Project configuration without hooks.** Both tools find `.prettierrc*` and
   `.markdownlint-cli2.*` themselves. Use the versions the project pins; these are a fallback:

   ```sh
   npx --yes prettier@3.10.1 --write path/to/document.md
   npx --yes markdownlint-cli2@0.24.2 path/to/document.md
   ```

3. **No project configuration.** Use this skill's, which wraps prose at 100 columns and exempts
   headings, tables and code blocks. Do not copy it into the project without a request.

   ```sh
   npx --yes prettier@3.10.1 --config <SKILL_DIR>/assets/prettierrc.json --write path/to/document.md
   npx --yes markdownlint-cli2@0.24.2 --config <SKILL_DIR>/assets/default.markdownlint-cli2.jsonc path/to/document.md
   ```

## Check the result

- Prettier's `printWidth` and markdownlint's MD013 `line_length` must match, or markdownlint flags
  lines that Prettier wrapped.
- A `globs` key in a markdownlint-cli2 configuration adds those files to every run, so a command
  naming one file can lint the whole tree.
- "Zero files", or a target that an ignore file excludes, is not a pass.
- Prettier can fold syntax it does not know into a paragraph, such as a Docusaurus `:::` admonition.
  Put a blank line inside each marker, or a `prettier-ignore` comment before the block.
