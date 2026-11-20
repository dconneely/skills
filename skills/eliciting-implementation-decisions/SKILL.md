---
name: eliciting-implementation-decisions
description: >-
  Elicit implementation decisions for an already-scoped software change. Use when asked to
  resolve architecture, persistence, API, access or operational details before coding, or to
  review a proposed implementation design with unresolved decisions. Not for business-story
  slicing (use refining-backlog-items), fully specified routine edits, or security architecture
  and threat-modelling reviews (use securing-by-design).
license: MIT
metadata:
  adaptedFrom: https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/skills/brainstorming/SKILL.md
  copyright: Copyright (c) 2025 Jesse Vincent
  modified: Standalone software-design elicitation; removes automatic skill chaining, commits, browser scripts and mandatory subagent review.
---

# Eliciting Implementation Decisions

Produce a bounded implementation design that distinguishes existing decisions, user selections,
delegated choices, proposals and unknowns. Preserve the user's stopping point: approval of a design
does not lift an implementation pause.

## Establish the Decision Boundary

1. Read the supplied requirements, existing design, relevant code and recorded decisions before
   asking questions. Finish when you can explain what exists, what changes and which choices the
   request actually leaves open.
2. Identify the consumer outcome, implementation scope and exclusions. Separate a prerequisite
   capability from a test fixture. Finish when the proposal does not disguise a mock or partial
   baseline as a completed runtime dependency.
3. Identify which choices the user has retained and which they have delegated. Finish when every
   proposed tool, architecture or behaviour has an explicit status rather than being attributed to
   the user by inference.

Do not reopen a confirmed rule merely because an older source called it provisional. Record a
genuine conflict and the affected choice instead. Gate only dependent implementation, not unrelated
work.

## Elicit Material Choices

Ask about gaps that change behaviour, interfaces, integrity, access, compatibility or delivery
scope. Do not ask the user to repeat facts available in the project.

Use an available question/elicitation tool. Start with the question whose answer changes the most;
group tightly related choices when the tool supports a form. Explain what each answer would change.
Offer concrete options only when there are real alternatives, not to manufacture a decision.

Check the following where applicable:

| Area                         | Decisions to establish                                                                                          |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Identity and ownership       | Identifier namespaces, relationship context, authoritative writer and protected fields.                         |
| Commands and reads           | Consumer intent, input branches, coherent results, errors, missing/empty distinctions and compatibility.        |
| Persistence and transactions | Selected abstraction, invariant scope, concurrency guards and atomic state/history/audit outcomes.              |
| Time and retries             | Effective versus recorded time, precision/ordering, idempotency, lost responses and outcome lookup.             |
| Access and data handling     | Trusted identity, permission boundaries, source admissibility and safe diagnostics.                             |
| Delivery and operation       | Required tests, reproducible dependencies, failure/restart behaviour and the limits of non-production evidence. |

Finish this stage when each material gap is resolved or has a precise dependent gate. Do not invent
field rules, numerical service targets, retention periods, coverage percentages or estimates.

## Compare Approaches

When alternatives materially differ, present the viable ones and their trade-offs in the project's
context. Include the simpler option. Recommend one with evidence; when only one is sensible, explain
why rather than inventing competing designs.

Record a delegated choice as your selection, not as the user's approval. A spike needs explicit
permission and a bounded question; its output is not automatically retained production code. Finish
when the selected approach and rejected alternatives can be traced to their reasons.

## Produce the Reviewable Design

Use the requested artefact and location. If no document was requested, return a concise inline
proposal rather than creating a planning directory.

Include the consumer outcome, scope/exclusions, chosen approach, interface and data implications,
material success/rejection/conflict/uncertainty examples, verification and unresolved gates. Use a
small decision register where it improves clarity:

| Decision                       | Value                           | Status/evidence                                         | Dependent gate                              |
| ------------------------------ | ------------------------------- | ------------------------------------------------------- | ------------------------------------------- |
| Specific implementation choice | Selected value or open question | Existing, user-selected, delegated, proposed or unknown | Only the behaviour/configuration it affects |

Read the design against the requirements before handing it over. Finish when every material rule has
an implementation/verification destination and every new choice has evidence or a proposal label. A
task count is not proof of size, feasibility or completeness.

## Approval and Completion

Obtain the review the user requested and record its exact scope. Distinguish approval of selected
directions from approval of the complete design, and both from implementation acceptance.

Finish with the selected decisions and the remaining gates. Do not automatically invoke another
skill or workflow, start a server, install dependencies, create product code or version documents.
Subsequent implementation follows the user's authorisation, not an automatic hand-off from this
skill.
