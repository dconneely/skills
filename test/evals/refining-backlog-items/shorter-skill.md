---
name: refining-backlog-items
description: >-
  Draft, review and split backlog items into outcome-based user stories and developer tasks. Load it
  before writing or judging any backlog item, however small: splitting an epic or a ticket too big
  for a sprint, writing a story or acceptance criteria for a feature, breaking a feature into
  developer tasks, turning notes or requests into backlog items, judging whether stories are good or
  INVEST, API consumer stories, and mapping existing tickets to alternative stories. Not for
  implementation design, estimates or release notes.
---

# Refining Backlog Items

Find small, useful changes in behaviour without losing or inventing requirements. Draft by default:
change a live tracker only when the user has authorised it.

## Take the Requirements From the Source

- Read the requirements, acceptance criteria and discussion before regrouping work. List every
  behaviour, rule, exception and constraint.
- Never fill a gap with invented content: business rules, response codes, limits, targets,
  estimates, priorities, assignees or deadlines.
- Where the status of a statement could be confused, label it as an agreed requirement, assumption,
  proposal or open question. For an open question, say who must decide it and what the answer
  changes.

## Separate Stories From Tasks

- A story gives a named consumer, which can be a calling system, a change they can observe. A
  technical layer, a test phase or documentation is not a story.
- Keep validation, permissions, integrity and required audit records in each story they apply to. Do
  not defer them to make a story small.
- Give each story acceptance criteria for success and for each relevant failure.
- Put developer tasks, when asked for, under the story they support. Together they cover its
  acceptance criteria and the team's definition of done. They are the team's proposal, not
  requirements.
- Keep a story that is already small and useful whole. Leave size to the team.
- Bugs, technical work and research keep their own form, without user-story wording. A research item
  states its question and the decision that waits for it.

## Show the Coverage

End a split or a set of new items with a compact map from each source behaviour or rule to the story
and criterion that covers it, or to a stated omission or open question. Map behaviours, not ticket
numbers, and check it in both directions: every source rule has a destination, and every criterion
has a source or is labelled as a proposal.
