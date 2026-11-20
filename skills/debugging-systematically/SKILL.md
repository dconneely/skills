---
name: debugging-systematically
description: >-
  Investigate complex software failures. Use for intermittent tests, multi-component faults,
  concurrency or timing failures, or repeated fixes that have not resolved the issue. Not for
  an already-explained routine syntax error.
license: MIT
metadata:
  adaptedFrom: https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/skills/systematic-debugging/SKILL.md
  copyright: Copyright (c) 2025 Jesse Vincent
  modified: Standalone evidence-led debugging; removes companion-skill requirements, unredacted diagnostics, scripts and unsupported failure-rate claims.
---

# Debugging Systematically

Locate the cause before selecting a fix. Keep an observation, a hypothesis, a confirmed cause and a
verified resolution distinct; a plausible explanation is not a demonstrated result.

## Phase 1: Establish the Failure

1. Read the complete relevant failure output, stack trace and affected contract. Note the unexpected
   observation and the expected result independently. Finish when the failure is specific enough to
   reproduce or investigate.
2. Reproduce with the smallest authorised input and environment. Record frequency and necessary
   conditions. If reproduction is blocked, identify the missing evidence; do not substitute an
   unapproved runtime, production access or real personal data.
3. Inspect relevant changes, dependency/configuration differences and working cases. Finish when the
   changed scope and environment assumptions are explicit.
4. Trace the invalid value or transition backwards from the failure to its caller and origin. Finish
   when the earliest demonstrated divergence is located, or the precise next observation needed to
   locate it is stated.

## Multi-Component Evidence

At each relevant boundary, compare what should cross it with what actually crosses it. Check
configuration propagation, transaction visibility and ownership as well as payload shape.

| Boundary             | Expected observation               | Actual observation              | Next discriminating check                 |
| -------------------- | ---------------------------------- | ------------------------------- | ----------------------------------------- |
| Caller to dependency | Contractually required input/state | Safe observed metadata or state | One check separating the remaining causes |

Prefer existing diagnostic facilities. If instrumentation is needed, obtain the required permission
and keep it scoped and temporary. Use policy-approved correlation metadata, presence/type
information and sanitised errors, not full bodies, environment dumps, credentials, tokens or
personal fields. Do not expand credential/keychain access merely because an upstream example used
it.

## Phase 2: Explain the Difference

Compare the failing path with a working path or the authoritative implementation contract. List
differences that could explain the observation, including lifecycle, clock, thread, transaction and
reference-context differences.

Read the relevant reference in context rather than copying a partial example. Finish when each
remaining candidate cause explains the failure and has a check that could disprove it.

## Phase 3: Test a Hypothesis

State one cause hypothesis and the evidence supporting it. Choose the smallest controlled probe that
distinguishes it from the alternatives. Change one causal variable rather than accumulating
unrelated fixes.

For asynchronous behaviour, wait on an observable condition with a bounded deadline. For races,
coordinate the relevant interleaving with deterministic barriers; an arbitrary sleep or a successful
final count alone does not prove intermediate consistency.

After the probe, record whether the hypothesis was supported, disproved or still unresolved.
Repeated failed attempts require revisiting the evidence and assumptions before another fix. A fixed
number of failures does not prove the architecture is wrong; a broader redesign needs its own
evidence and approval.

## Phase 4: Fix and Verify

Only enter this phase when the cause is supported and implementation is authorised.

1. Capture a focused regression case that fails for the demonstrated reason. Use the existing runner
   or an explicitly approved reproduction harness; no companion skill is required.
2. Fix the originating defect and tightly coupled effects. Add independent boundary guards only
   where the requirement justifies them, not to hide the incorrect source value.
3. Run the smallest relevant tests and required format/analysis checks. Inspect actual output and
   whether intended checks ran. Expand verification when new failures or unresolved concerns require
   it.
4. Check the original observable failure and affected side effects, not only compilation or a
   command's exit code. Finish when the regression is resolved and dependent behaviour is preserved,
   or plainly report what remains unverified.

## Completion

State the demonstrated cause, the meaningful fix and any remaining limits. If the evidence shows an
external or environmental problem, distinguish mitigation from repair of that cause. Appropriate
timeout/retry handling still needs the relevant consistency and outcome guarantees.

This skill does not authorise persistent diagnostic settings, remote data collection, automatic Git
operations, dependency installation or a wider implementation scope.
