---
ownership: authored
---

# Shared review checklist

Each single-agent pass and each of the three discovery reviewers use all applicable sections against
the whole change. Trace actual consumers rather than demanding a protection merely because it
appears below. Report a non-applicable check or inaccessible dependency as such.

## Diff-First Investigation and Finding Quality

- Start from the complete diff and form specific questions about behaviour the change may break. Use
  targeted path discovery and search before reading focused file ranges. Batch independent discovery
  and reads; do not map the repository without a question that requires it.
- If a search fails, simplify it once. If a path is uncertain, discover it instead of guessing. Read
  unchanged callers, guards, consumers and tests when they could verify or refute a candidate.
- Verify each candidate against the declared snapshot. It must be relevant, code-specific and
  actionable, with a reachable trigger and useful consequence. Do not report generic best-practice
  advice or personal style preferences. Support convention findings with the established local rule
  and concrete inconsistency.
- For security findings, verify the specific vulnerable flow and plausible impact; do not repeat a
  generic warning without evidence from the code. Record whether the issue is introduced,
  exacerbated, pre-existing or unrelated. Unchanged lines may provide evidence, but do not by
  themselves establish that the change introduced the issue.

## Contracts and Effective Defaults

- Compare documented claims with runtime behaviour, including the feature absent, disabled and
  enabled, combinations of independent controls and preservation of existing user options.
- Trace changed interfaces, configuration, data shapes and dependencies through unchanged consumers
  and supported variants. Check serialisation, classloading and packaging where they apply.
- Inspect shared hooks and all relevant callers. Check protocol, direction and provider exclusions
  in both success and failure paths.

## Failure Paths and State

- Trace expected, exceptional, missing, empty and realistically malformed inputs. Inspect nested
  exception causes and overlapping classification rules for specificity and precedence.
- Trace partial success, cancellation, retries, repeated initialisation, state reuse, cleanup and
  concurrency where the changed code makes them relevant.
- Compare sibling implementations and real versus test paths. Check that existing guards or
  contracts do not already prevent the proposed failure.

## Diagnostics and Trust

- Verify that recorded protocol, direction, outcome and classification match the actual event. Trace
  fields the contract excludes, including raw errors, credentials and key material.
- Compare effective policies and enforcement before and after the change. Check optional provider
  isolation and what custom application configuration can override.
- For reflection or instrumentation, inspect actual target signatures and runtime support.
  Unavailable internals are a validation limitation, not proof of compatibility.
- Keep general defensive advice separate from a demonstrated failure. An explicit request to hunt
  exploitable vulnerabilities belongs to the dedicated security reviewer, not this ordinary review.

## Tests and Supported Dimensions

- Map changed behaviour to specific assertions, including negative cases and positive controls. A
  rejection test is not useful proof if valid inputs fail as well.
- Distinguish test source inspection, executed results and proposed checks. Tie executed evidence to
  its snapshot; evidence predating an option or default change may be stale.
- Map relevant runtime, architecture, provider, transport and feature-mode dimensions to checks that
  actually select them. A matrix label or green native job is not proof of another platform.
- Keep a concrete missing test or unexecuted release path as a validation gap unless its source
  establishes an actual defect.

## Publication and Operations

- Trace build, candidate selection, test, scan and promotion to the exact artefact identity. Inspect
  conditionals, job dependencies, platform selection and failure handling.
- Review release-only paths separately from PR jobs. Check rollout order and rollback limitations
  where consumers span versions.
- Check resource ownership, bounded growth and material operational costs only where a reachable
  path gives a concrete consequence.

## Conventions and Scope

- Verify naming, documentation and conventions against established repository rules and nearby
  patterns. Keep concrete inconsistencies distinct from personal preferences.
- Check the base version to label introduced, exacerbated and pre-existing issues accurately. Report
  material pre-existing dependencies separately instead of silently expanding the PR.
- Inspect existing deterministic checks. The coordinator can report established automation failures
  separately; an agent's speculation about build or lint failure is not an executed result.
