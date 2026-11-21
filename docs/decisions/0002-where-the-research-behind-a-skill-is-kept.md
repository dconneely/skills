---
status: "accepted"
date: 2026-11-21
decision-makers: David Conneely
---

# 2. Where the research behind a skill is kept

## Context and Problem Statement

Several skills under `skills/` were designed by surveying published skills, style guides and
tools: which ideas to adopt, which to reject, and why. Before this decision, there were no
research notes; each finding went in the decision record or plan entry that rested on it. A skill
survey fits neither. It holds dozens of findings rather than one choice, and it stays useful after
any plan entry is deleted.

`refining-backlog-items` kept its 50-skill comparison in its own `references/`, and it was deleted
because a skill's files are product, installed on every machine and loaded by agents for the task,
not for maintaining the skill. Its reasons were then lost except for the citations in
`references/sources.md`. Without a record of what was assessed and rejected, the next change to a
skill repeats the survey or re-proposes a rejected idea.

## Considered Options

- Keep findings only in decision records, plan entries and commit messages
- Keep a research note inside each skill's `references/`
- Keep research notes under `docs/research/`, outside the product

## Decision Outcome

Chosen option: "Keep research notes under `docs/research/`, outside the product", because the
findings are for whoever maintains a skill, not for the agent using it, and a note can hold many
findings and their sources in one place that outlives a plan entry.

A note covers one skill or a family of related skills, records the survey's date, scope and method,
pins each source to a revision, and says for each candidate what was adopted, where, and why the
rest was not. It states findings, not the session that produced them. A skill keeps its own
attribution and licence notices, as `AGENTS.md` requires; the note does not replace them. A skill
does not link to its note, because the skill is installed and used outside this repository.

This does not settle research notes for anything other than skills; those findings still go in the
record or plan entry that rests on them.

### Consequences

- Good, because a later change to a skill starts from the last survey, including what was rejected.
- Good, because the skills stay free of material their users do not need.
- Bad, because a note goes stale as its sources change; its date and pinned revisions say how stale.
- Bad, because the documentation map gains another artefact to keep current.
- Neutral: a skill's citations sit in two places, its own notices for attribution and the note for
  the reasoning.
