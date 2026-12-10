---
ownership: authored
---

# Reviewer evidence

Public documentation and the motivating pull request were checked on 9 December 2026. This reference
explains the local procedure's checks; it is not a copy or reconstruction of an internal prompt.

## What is publicly documented

GitHub describes code review as a purpose-built combination of models, prompts and system
behaviours. Its [code review overview][overview] describes project context gathering and notes that
agentic capabilities can fall back to a more limited review when the necessary environment is
unavailable. The public material checked did not expose the service's system prompt or a built-in
reviewer skill.

GitHub publishes a [review-code prompt example][example] for Copilot Chat. That example is not
identified as the prompt used by the online pull request reviewer. This local skill does not copy
it.

The [usage documentation][usage] describes:

- Lite, Balanced and Max review effort, with Adaptive selection also available in public preview.
  Max uses multiple high-reasoning models; repeated local runs are not equivalent to that service.
- Head-branch repository and path-specific custom instructions, agent instructions and relevant
  repository skills under `.github/skills`.
- Skill and tool attributions on comments, plus session logs showing tool use. The REST API exposes
  review effort and comment severity and sources.
- Re-reviews that can repeat resolved or downvoted comments. Replies to review comments are not
  visible to Copilot, and Copilot does not reply to them.

A personal local skill does not automatically become available to the hosted reviewer. Sharing a
review skill through a repository's `.github/skills` is a separate, user-authorised change.

## What PR 7 actually showed

The [BCJSSE and TLS diagnostics PR][pr] had four Copilot reviews on 8 December 2026, all recorded as
Balanced. Its 23 changed files crossed Java instrumentation, image packaging, tests, documentation
and publication workflows. The API returned two distinct inline comments, both Medium, and empty
`copilot_code_review_sources` arrays for both. Those arrays do not identify a skill or prove that no
other context was used.

| Review    | Inline issue state                           | Additional overview concerns                                                              |
| --------- | -------------------------------------------- | ----------------------------------------------------------------------------------------- |
| 10:04 UTC | Two new issues                               | ARM64 publication coverage and incorrect DTLS diagnostics.                                |
| 12:53 UTC | Architecture issue resolved; DTLS still open | Final argument integration checks and the release ARM64 path remained unvalidated.        |
| 15:12 UTC | No open inline issues                        | Nested signature errors might be misclassified as hostname failures.                      |
| 23:45 UTC | No open inline issues                        | Release-only ARM64 validation and human review of provider and instrumentation internals. |

The first [inline finding][architecture] identified tests that selected the native AMD64 platform
even though the workflow published AMD64 and ARM64. The [second finding][dtls] identified a shared
SunJSSE hook that also received DTLS handshakes, despite diagnostics claiming a TCP/TLS scope.

Later commits added architecture gates, DTLS regression tests and more specific error
classification. The final overview still asked for validation of a release-only path. This was not a
sequence of four reviews each discovering a new inline defect.

## How this informs the local skill

- Trace documented exclusions through shared callers, including both success and failure callbacks.
- Trace the tested artefact and architecture through promotion, rather than counting green jobs.
- Challenge error classification with nearby failure categories and nested exceptions.
- Recheck integration evidence after option or default changes.
- Read overview concerns as well as inline findings, separating defects from unexecuted validation
  and human-review questions.

These are risk-based checks inferred from one PR, not a measured prediction model. No comparative
behavioural evaluation has established a catch rate for this skill. Run different passes, reconcile
fixes against the final snapshot and retain human review for unresolved security or compatibility
assumptions.

[overview]:
  https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review
[usage]: https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-code-review
[example]:
  https://docs.github.com/en/copilot/tutorials/customization-library/prompt-files/review-code
[pr]: https://github.com/ministryofjustice/laa-base-container-images/pull/7
[architecture]:
  https://github.com/ministryofjustice/laa-base-container-images/pull/7#discussion_r4839039743
[dtls]: https://github.com/ministryofjustice/laa-base-container-images/pull/7#discussion_r4839039821
