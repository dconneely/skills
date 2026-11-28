# Adopt the documentation kit

Worksheet for Step 4 of doc-kit's `ADOPTING.md`. **Disposable** - delete it, and its
`docs/plan/README.md` entry, when the migration lands.

Fill the inventory completely before moving any file. Deciding everything first is what keeps the
repository consistent at every point rather than only at the end, which matters because this work
gets interrupted.

## Inventory

Every documentation file that came from the owner's dotfiles. The import renamed `agents/skills/` to
`skills/`, `test/unit/` to `test/` and the dotfiles' record of where research is kept to ADR-0002.
It also rewrote every version of these files and every commit message to drop what concerned only
the dotfiles, with the owner's permission, including ADR-0002's, so the fixes below are already in
the history.

**Disposition** is exactly one of `move`, `split`, `absorb`, `archive`, `delete` or `leave`, as
`ADOPTING.md` Step 4b defines them.

| File or location                                     | Content   | Destination | Disposition | Notes                                                                                                                                                    | Status |
| ---------------------------------------------------- | --------- | ----------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ |
| `skills/*/` (11 skills, 49 Markdown files)           | procedure | -           | leave       | Product. No stale references                                                                                                                             | done   |
| `docs/decisions/0002-where-the-research-...-kept.md` | rationale | -           | leave       | Heading renumbered from `# 9.`, path fixed, and the dotfiles' record it cited described instead                                                          | done   |
| `docs/howto/run-skill-evals.md`                      | procedure | -           | leave       | Paths to the skills fixed, and the dotfiles' record it cited dropped                                                                                     | done   |
| `docs/research/0000-template.md`                     | template  | -           | leave       | Identical to doc-kit v0.13.0's template                                                                                                                  | done   |
| `docs/research/0001-...-backlog-refinement.md`       | finding   | -           | leave       | Links to the skill fixed                                                                                                                                 | done   |
| `docs/research/0002-...-documentation-skills.md`     | finding   | -           | leave       | Links fixed; the dotfiles' `agents/AGENTS.md` now "the owner's global agent instructions"                                                                | done   |
| `docs/research/0003-...-securing-github-actions.md`  | finding   | -           | leave       | Links fixed; cited commits now name this history's commits; the dotfiles' plan dropped. The `eca52a5 -> 986c2dc` pairs are tree IDs, which are unchanged | done   |
| `docs/research/0004-...-writing-ste.md`              | finding   | -           | leave       | Links fixed; cited commits now name this history's commits                                                                                               | done   |

## Decisions found

None beyond ADR-0002. The skills' own references hold their reasons, as product.

## Findings found

None outside `docs/research/`.

## Sources outside the repository

The owner's dotfiles, which are private, keep the record that the skills moved here and the history
before the import. Out of scope: nothing here may depend on reading them.

## Blocked

Nothing.

## Before deleting this file

Everything above must have been emptied into its proper home. Check that nothing here is the only
surviving record of a decision, a finding, or an out-of-scope source.
