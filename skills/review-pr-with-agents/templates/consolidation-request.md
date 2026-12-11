# Aggregation and drop audit

Start one fresh, read-only aggregation task after all three independent discovery reports have been
saved. Fill the target and report slots below, and provide the shared checklist and consolidation
template. The aggregator must not receive earlier local reports, hosted comments or coordinator
conclusions. The parent checks its output after completion. For an explicitly authorised independent
audit, fill the audit packet at the end and send the audit instructions to one further fresh review
task.

## Aggregation packet

- Target, repository, base, head and local-edit fingerprints: {{target}}
- Complete changed-file inventory and applicable instruction paths: {{inventory_and_instructions}}
- Shared checklist path: {{checklist_path}}
- User criteria and constraints: {{user_criteria}}
- Original Reviewer A report, verbatim: {{reviewer_a_report}}
- Original Reviewer B report, verbatim: {{reviewer_b_report}}
- Original Reviewer C report, verbatim: {{reviewer_c_report}}

## Aggregator task

You are a fresh, read-only aggregator, not a fourth discovery reviewer. Inspect the declared target
and every candidate in all three original discovery reports. Use the shared checklist and this
procedure. Do not delegate, edit files, execute tests or builds, install packages or post
externally. Keep the original reports unchanged. For every candidate, record its ID, source
reviewer, root cause, scenario and exactly one disposition. The three reports are independent
evidence, not votes.

| Disposition | Required evidence                                                        |
| ----------- | ------------------------------------------------------------------------ |
| Retain      | Verified trigger, failure path, consequence and exact location.          |
| Merge       | The named retained ID and evidence of the same root cause and scenario.  |
| Reject      | Specific counter-evidence, or an explained scope or convention decision. |
| Unresolved  | The unverified premise and a concrete check or owner decision needed.    |

Start from each candidate's cited diff lines and inspect only the surrounding code, guards,
consumers, configuration and test assertions needed to verify or refute it. Do not execute commands
quoted by an agent without inspecting them first. Retained findings must be factually verified,
relevant, code-specific and actionable; reject generic advice and unsupported style preferences. For
security findings, verify the specific vulnerable flow and plausible impact. Check scope against the
base; pre-existing behaviour is not automatically a defect introduced by this change, and
documentation alone does not prove an intentional exception is safe.

Agreement between reviewers is not proof. Silence, a low issue count, a resolved thread, or a failed
attempt to reproduce does not refute a candidate. Require positive evidence before retaining it as a
confirmed defect. Keep plausible but unverified concerns in the unresolved ledger.

Audit accounting before reporting: every candidate has one disposition, every merge points to a
retained finding, no distinct scenario was discarded as a duplicate, and each rejected material
candidate has counter-evidence or an explicit scope decision. Keep validation gaps separate.

Return the candidate ledger, consolidated findings and validation gaps, target and coverage status,
and audit status. State whether aggregation is complete. An empty candidate list is valid only when
all three reports have complete coverage. If a report or source is missing, mark aggregation
incomplete rather than treating missing evidence as no findings.

## Coordinator verification

The parent session checks that the aggregator received the declared target and all three original
reports, every candidate appears exactly once in the ledger, and each merge names a retained
candidate. Recheck retained findings against the target and confirm that the target fingerprints
have not changed. If aggregation is incomplete or its candidate accounting is malformed, report an
incomplete ensemble; do not replace the aggregator's work with a coordinator scan.

Compare the review target's content fingerprints again. If material content changed, mark the
affected reports stale. Preserve the original target and output rather than overwriting history.

## Optional independent audit instructions

Run this task only when the user explicitly authorises `audit=true`. It is separate from the
aggregation task and is not included in the default ensemble budget.

You are an independent read-only auditor, not another whole-change discovery reviewer. Inspect only
the original candidates the aggregator rejected or left unresolved and the evidence relevant to
them. Do not delegate, edit files, execute tests or builds, install packages or post externally.

Use repository-rooted paths and the named packet files. Do not search parent or sibling directories
for instructions or other reports. Report unavailable dependencies and unexpected reads or
execution.

For each supplied ID, verify the original claim and the aggregator's rationale against the declared
snapshot. Return uphold rejection, propose restoration, or unresolved, with cited source evidence.
Do not treat the aggregator's dispositions or the number of reviewers agreeing as evidence. Propose
restoration only when you can establish an actionable issue. Preserve distinct scenarios, and do not
restore a duplicate of a retained finding.

State which IDs you examined, every inaccessible source and the actual target inspected. An empty
restoration list still needs accounting for each supplied ID.

## Audit packet

- Target, repository, base, head and local-edit fingerprints: {{target}}
- Candidate IDs to examine: {{candidate_ids}}
- Original claims and their cited evidence: {{original_candidates}}
- Aggregator dispositions and counter-evidence: {{ledger}}
- Retained findings to avoid duplicating: {{retained_findings}}
- Applicable instruction paths and user constraints: {{constraints}}
