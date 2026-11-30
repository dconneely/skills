---
ownership: authored
adaptedFrom: https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-threat-model
license: Apache-2.0
copyright: "The upstream skill states no copyright holder; its licence retains an unfilled copyright template."
modified: "Adapted report structure and evidence requirements into section, identifier and verification guidance for the local threat-model template and validator. Full terms in ../LICENCE."
---

# Writing the Report

Read this at step 8 of the skill, before writing the threat model document, and work through it to
the checklist at the end.

## The Document

A single Markdown document, filled in from
[templates/threat-model.md](../templates/threat-model.md), with these sections in this order. The
validator checks for the same section titles as the template; keep this list, the template and
`scripts/check_threat_model.py` in sync.

1. **Summary** - the top risk themes, the single points of failure, and the first three to five
   actions to take.
2. **Scope and assumptions** - in-scope and out-of-scope parts, assumptions, open questions, and the
   revision the model describes, as in
   [keeping-the-model-current.md](keeping-the-model-current.md#what-makes-a-model-stale).
3. **Coverage** - each top-level directory, deployable unit and integration, as modelled or set
   aside with a reason.
4. **System model** - components, data flows and trust boundaries, with a Mermaid data-flow diagram.
5. **Assets and actors** - assets with their security objectives, and actors with their capabilities
   and non-capabilities.
6. **Threats** - one table: ID, element or flow, STRIDE or LINDDUN category, OWASP category and CWE,
   abuse path, likelihood, impact, priority, treatment.
7. **Controls** - one table: ID, threats addressed, layer, function, existing or proposed, evidence,
   ASVS requirement, test.
8. **Single points of failure** - each high or critical threat with fewer than two independent
   controls.
9. **Residual risk** - each accepted or transferred threat, with the reason and who accepted it.
10. **Action plan** - one row per action, in order: what, closes, where, done when, effort, risk,
    depends on, status.
11. **Challenge log** - what the challenge in step 6 checked, how, and what it changed.

In focused mode, only sections 1, 2, 4, 6, 7, 8 and 10 are required.

Threat (`TM-001`), control (`C-001`) and action (`ACT-001`) IDs are stable: never renumber them, so
later updates, issues and code review can refer to them. Mark an obsolete item as removed instead of
deleting it. For each critical threat, include its attack tree under the threats table, as in
[defence-in-depth.md](defence-in-depth.md#attack-trees-for-critical-threats).

## Validating the Report

[scripts/check_threat_model.py](../scripts/check_threat_model.py) checks a written report
mechanically: required sections for its mode, unique IDs and resolving references, the two-control
rule or a single-point-of-failure entry for every high or critical threat, an attack tree for every
critical threat, complete actions, ASVS 5.0.0 and OWASP identifiers that exist, CWE identifiers that
exist in CWE 4.20 and are not prohibited or discouraged for mapping, evidence paths that are
relative and exist inside the repository with matching letter case, leftover template placeholders,
and secret-shaped strings. It needs Python 3.9 or later and nothing else, and changes nothing.

```sh
python3 <skill-directory>/scripts/check_threat_model.py docs/threat-model.md --repo .
```

It exits 0 when every check passes, 1 when any fails, and 2 on a usage error. It cannot judge
whether threats are real or controls are independent; that is what the challenge step is for.

## Verification Checklist

- [ ] Every component, flow and existing control has an evidence anchor or is listed as an
      assumption
- [ ] Runtime, build and release, and test or example code are modelled separately
- [ ] Every top-level directory, deployable unit and integration is modelled or set aside with a
      reason
- [ ] Every trust boundary appears in at least one threat
- [ ] Every element received each applicable STRIDE category; elements that hold or move personal
      data also received LINDDUN
- [ ] Every entry point found is either covered by a threat or stated as out of scope
- [ ] Each threat has likelihood and impact with a one-sentence reason, and a treatment
- [ ] Each threat has an OWASP category and a CWE where one fits, with the edition year
- [ ] The challenge pass re-checked every existing control, high or critical rating, and claimed
      pair of independent controls, and its result is recorded
- [ ] Every high or critical threat has at least two independent controls, or appears under single
      points of failure
- [ ] Every critical threat has an attack tree, and every path through it meets two independent
      controls or is listed as a single point of failure
- [ ] Every proposed control or design change has an action with where, done-when, effort and risk,
      and the summary names the first actions
- [ ] Every control maps to an ASVS 5.0 requirement, or for the supply chain a SLSA level, where one
      applies, and to a test or a stated verification method
- [ ] Every accepted or transferred threat names a reason and an owner
- [ ] The assumption check-in happened, and the answers, or their absence, are reflected
- [ ] No secret values appear in the document
- [ ] Threat and control IDs from any earlier version are preserved
