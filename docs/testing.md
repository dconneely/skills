# Testing

The test strategy, and - the part that only lives here - what is deliberately **not** covered.

## What is verified

- **Skill scripts.** `test/` holds a regression suite for each skill whose scripts check documents
  (`writing-documentation`, `securing-by-design`), one for `authoring-skills`' review script, one
  for `running-agent-clis`' runner, with a stub in place of an agent CLI, and one for
  `prepare-for-publication`'s settings comparison, with stub answers in place of GitHub's.
- **Installation.** `test/install.sh` installs into scratch homes, with stub agent commands on
  `PATH`, and checks every rule in the specification's "Installation": which folders get links,
  backups and their rollback, dangling links, pruning and dry runs. It never touches the real home.
- **Lint.** `.pre-commit-config.yaml`'s hooks check Markdown with the owner's shared hooks, shell
  scripts with ShellCheck, Python with Ruff, spelling with `typos` (UK English, its exemptions in
  `typos.toml`), the documentation with doc-kit's checks, the workflows with actionlint, and each
  change and commit message for personal details and secrets.
- **Skill behaviour.** Whether a skill improves an agent's output over a baseline is measured by
  hand, with [`howto/run-skill-evals.md`](howto/run-skill-evals.md), and recorded in a research
  note. `test/evals/<skill>/` holds a skill's evaluation fixtures, synthetic and deliberately
  flawed, with their answer keys.

## What is verified only approximately

Evaluations sample a few agent sessions per case, so a result is evidence for one model and harness
at one time, not a guarantee. Each research note states its confidence.

## What is deliberately not covered

- **Skills without an evaluation.** Only some skills have been evaluated; the rest are checked for
  structure only.
- **The runner against real agent CLIs.** Its suite checks the command lines it builds and runs a
  stub; whether those commands still work with a CLI's current version shows only when an evaluation
  or a delegated task runs through it.

- **Applying GitHub settings.** `prepare-for-publication`'s commands that change a repository are
  not tested, because each needs a real repository to change.

## Running them

Run each suite with `sh`, for example `sh test/install.sh`, or every suite with `sh test/test.sh`;
each needs only POSIX sh, and the checker suites Python 3.9 or later.

`prek install` sets up the hooks, which run on each commit: every hook pinned in the configuration,
and the suites whose skill or test the commit changes. Gitleaks, actionlint and pinact need to be on
`PATH`, and lychee for the link check; prek installs the rest. `prek run --all-files` runs them on
everything.

CI (`.github/workflows/ci.yml`) runs the hooks on every file, Gitleaks over the whole history, and
every suite and an installer dry run on Ubuntu, macOS and Windows. It skips the personal-details
check, whose patterns are on each committer's machine, so run
`prek run --stage manual check-pii-files --all-files` and
`prek run --stage manual check-pii-history` after adding a pattern.
`prek run --stage manual check-links --all-files` checks links. Evaluations follow the how-to.
