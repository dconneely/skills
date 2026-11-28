# Testing

The test strategy, and - the part that only lives here - what is deliberately **not** covered.

## What is verified

- **Skill scripts.** `test/` holds a regression suite for each skill whose scripts check documents
  (`writing-ste`, `writing-documentation`, `securing-by-design`), one for `authoring-skills`' review
  script, and one for installing the skills. They came from the owner's dotfiles and still source a
  helper that did not come with them, so none runs here yet; the plan's "Test and check the
  repository" entry covers it.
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

Nothing runs automatically yet. Evaluations follow the how-to.
