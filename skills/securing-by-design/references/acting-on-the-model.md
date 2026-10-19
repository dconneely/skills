---
ownership: authored
adaptedFrom:
  - https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-best-practices
  - https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
license: Apache-2.0 AND MIT
copyright:
  - "The OpenAI skill states no copyright holder; its licence retains an unfilled copyright template."
  - "GitHub, Inc."
modified: "Adapted the incremental remediation procedure and effort levels into a design-action workflow with verification and issue-creation safeguards. Full terms in ../LICENCE."
---

# Acting on the Model

Read this when turning a threat model into an action plan, and when asked to carry out an action:
add a control, make a design change, or raise issues for the work.

## Contents

- The action plan
- Ordering the actions
- Writing an action
- Carrying out an action
- Controls outside the code
- Tracking progress
- Raising issues

## The Action Plan

The action plan is the part of the report that people act on. Build it from the threats and controls
tables after the challenge pass, so that every action rests on checked claims. Each proposed
control, design change, and accepted gap that needs a decision becomes one action:

| Field      | Content                                                                                       |
| ---------- | --------------------------------------------------------------------------------------------- |
| ID         | Stable, such as `ACT-001`                                                                     |
| Action     | One change, stated as an outcome: "Reject invoice reads for another tenant in the data layer" |
| Closes     | The threat and control IDs it implements, such as `TM-004`, `C-007`                           |
| Where      | The files, configuration or settings to change                                                |
| Done when  | The test or check that proves it, from the control's verification                             |
| Effort     | Small, medium or large                                                                        |
| Risk       | What the change could break, and for whom                                                     |
| Depends on | Other action IDs, or a decision                                                               |
| Owner      | Only if known; never guess                                                                    |
| Status     | Open, in progress, done, or declined (with the reason)                                        |

Effort: **small** is a configuration change or a fix in one file; **medium** touches several files
or adds a new check; **large** changes the design, adds a component, or needs another team. Do not
give durations.

## Ordering the Actions

Order the plan so that the first actions remove the most risk soonest:

1. **Contain what is already exposed.** A committed secret, an endpoint open now, or a control the
   model claimed but the challenge pass could not find. Rotating a disclosed credential comes before
   any fix to the code that leaked it.
2. **Close single points of failure on critical threats.** Often the fastest second control is a
   detective or limiting one, such as an alert or a rate limit; add it first, then the stronger fix.
3. **Eliminate cheaply.** A design change that removes a high threat with small effort, such as
   dropping a field or an unused endpoint, beats adding controls.
4. **Close the remaining high and critical gaps**, small effort first within each priority.
5. **Medium and low** go to the backlog in priority order.

The summary of the report names the first three to five actions, so that a reader who goes no
further still knows what to do next.

## Writing an Action

- **One change per action.** An action that needs two pull requests is two actions.
- **State the outcome, not the activity.** "Add an owner check to `InvoiceRepository.findById`"
  rather than "review invoice authorisation".
- **Make "done" testable.** Name the abuse-case test from the control's verification, and the
  positive test that shows legitimate use still works.
- **Name the risk of the change.** Security fixes are often declined because they break something;
  say what might break, such as clients that send unexpected fields or rely on a permissive CORS
  rule, and how to roll the change out safely.
- **Keep exploit detail proportionate.** Say what is wrong and where; do not include working attack
  payloads in an action that may be copied into a tracker.

## Carrying Out an Action

When asked to implement an action, do one at a time:

1. **Recheck the gap at the current revision.** Read the evidence again; if the control now exists,
   update the model instead of the code.
2. **Write the abuse-case test first, and run it.** It should fail, which proves the gap. If it
   passes, the control exists or the test is wrong; resolve which before going on.
3. **Make the smallest change that enforces the control at the last trusted decision point**,
   following the repository's conventions and the technology references, not memory.
4. **Run the abuse-case test, the positive test, and the repository's own tests.** Check the risk
   the action named: callers, clients, and configuration that the change affects.
5. **Update the model in the same change.** Set the control to existing, with its evidence; record
   the threat's new rating; mark the action done. Keep every ID.
6. **Hand over one reviewable change**, with the action, threat and control IDs in its description.
   Follow the repository's rules for committing and pushing; where it has none, leave both to the
   user.

If the change turns out larger than the action described, stop and split the action rather than
widening the change.

## Controls Outside the Code

Some controls live in a cluster, an identity provider, a cloud account or a repository setting. For
these:

- Prefer configuration as code in the repository, such as a manifest, policy or Terraform file, with
  a check in CI, so the control is visible and versioned.
- Otherwise, write the exact steps for the owner and a command or query that verifies the result,
  and leave the action open until someone confirms it.
- Never apply changes to live systems from this skill.

## Tracking Progress

The action plan in the threat model is the tracker unless the team uses an issue tracker. When the
model is updated, set each action's status from evidence: an action is done when its test exists and
passes, not when someone says so. A declined action records who declined it and why, and its threat
moves to residual risk.

## Raising Issues

Offer to turn actions into issues; do not create them unasked. Before creating any:

- **Check the repository's visibility.** In a public repository, an issue describing an unfixed
  vulnerability discloses it. Use the platform's private channel instead, such as a GitHub security
  advisory, or keep the action in a private tracker.
- **Show the list first**: title, labels and body for each issue, and wait for confirmation.
- **One issue per action**, titled with the action ID and outcome, such as
  `[ACT-003] Reject invoice reads for another tenant in the data layer`. The body carries the threat
  and control IDs, priority, where, done-when, risk and dependencies, and links back to the threat
  model.
- **Record the issue link** against the action in the model, so the two stay connected.

With the GitHub CLI, for example:
`gh issue create --title "<title>" --body-file <file> --label security`. Create issues only after
the user has confirmed the list.

## Sources

- OpenAI, [`security-best-practices` skill][openai-bp]: fixing one finding at a time without
  breaking behaviour the project relies on, through its own change and test flow, adapted here.
- GitHub, [`threat-model-analyst` skill][github-tm]: effort levels without durations, adapted here.
- Anthropic, [`claude-security` plugin][claude-security]: one reviewed change per finding, followed
  here.
- GitHub, [Creating a repository security advisory][gh-advisory]

[openai-bp]:
  https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-best-practices
[github-tm]:
  https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
[claude-security]:
  https://github.com/anthropics/claude-plugins-official/tree/ea10b213686c90bb1984b2016937310e05336cf3/plugins/claude-security
[gh-advisory]:
  https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/creating-a-repository-security-advisory
