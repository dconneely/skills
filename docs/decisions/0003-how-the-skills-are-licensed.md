---
status: "proposed"
date: 2026-11-28
decision-makers: {the owner - required once the status is not "proposed"}
---

# 3. How the skills are licensed

## Context and Problem Statement

The repository is to be published. Six skills carry their own `LICENCE`. Five adapt other projects'
material, whose terms (MIT, Apache-2.0, CC BY 4.0) require that their notices travel with it. One,
`refining-backlog-items`, is written here, and named its copyright holder as "refining-backlog-items
contributors", though it has one author. The other skills, the documents and the scripts carry no
licence at all, so they grant no one the right to use them.

## Considered Options

- One licence file per skill
- One MIT `LICENCE` at the root for everything written here, with adapted skills keeping their own
- One root `LICENCE` naming every third-party source too

## Decision Outcome

Chosen option: "One MIT `LICENCE` at the root for everything written here, with adapted skills
keeping their own", because one notice covers everything the owner wrote, and each adapted skill
keeps its sources' terms beside the material they cover, as those terms require.

A skill written here carries no licence file, `license` field or copyright notice. A skill that
copies or adapts another project's material keeps a `LICENCE` holding its sources' terms, and each
copied or adapted file says where it came from (`AGENTS.md`).

### Consequences

- Good, because the owner's work has one notice, naming the owner.
- Good, because each adapted skill still carries the terms its sources require, wherever it is
  copied.
- Bad, because whoever copies a skill written here, alone, must find the root `LICENCE` and keep its
  notice.
