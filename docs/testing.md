# Testing

The test strategy, and - the part that only lives here - what is deliberately **not** covered.

## What is verified

- **Skill scripts.** `test/` holds a regression suite for each skill whose scripts check documents
  (`writing-ste`, `writing-documentation`, `securing-by-design`) and one for `authoring-skills`'
  review script.
- **Installation.** `test/install.sh` installs into scratch homes, with stub agent commands on
  `PATH`, and checks every rule in the specification's "Installation": which folders get links,
  backups and their rollback, dangling links, pruning and dry runs. It never touches the real home.
- **Skill behaviour.** Whether a skill improves an agent's output over a baseline is measured by
  hand, with [`howto/run-skill-evals.md`](howto/run-skill-evals.md), and recorded in a research
  note.

## What is verified only approximately

Evaluations sample a few agent sessions per case, so a result is evidence for one model and harness
at one time, not a guarantee. Each research note states its confidence.

## What is deliberately not covered

- **Skills without an evaluation.** Only some skills have been evaluated; the rest are checked for
  structure only.

## Running them

Run each suite with `sh`, for example `sh test/install.sh`; each needs only POSIX sh, and the
checker suites Python 3.9 or later. Nothing runs them automatically yet. Evaluations follow the
how-to.
