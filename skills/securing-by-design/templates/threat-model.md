<!--
Template provenance; delete this comment from the filled-in document, which is the user's own work.
Adapted from
https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-threat-model
(Apache-2.0; the source states no copyright holder) and
https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
(MIT, GitHub, Inc.): the threat-table columns and fill-in report skeleton, with control mappings,
coverage, residual risk, challenge and action records added. Full terms in the skill's LICENCE.
Front matter is not used here because an agent filling in the template would copy it.
-->

# Threat Model: <!-- system or feature name -->

<!--
Fill in every section the mode requires, and delete the rest in focused mode. Replace each comment,
this one included, with content, or with "None" and a reason. Keep IDs stable across versions: never
renumber, mark removed items as removed. Check the result with scripts/check_threat_model.py.
-->

- **Mode:** <!-- full or focused -->
- **Revision modelled:** <!-- tag or commit subject, and commit SHA; or design document version -->
- **Date:** <!-- YYYY-MM-DD -->
- **ASVS level:** <!-- L1, L2 or L3, with the reason, and whether the owner confirmed it -->
- **Changes since the previous version:** <!-- or "First version" -->

## Summary

<!-- One paragraph: top risk themes and single points of failure. -->

**First actions:** <!-- the first three to five action IDs and outcomes from the action plan -->

## Scope and Assumptions

- **In scope:** <!-- paths, services, design areas -->
- **Out of scope:** <!-- with reasons -->

| ID    | Assumption | Affects | Confirmed by |
| ----- | ---------- | ------- | ------------ |
| A-001 |            |         |              |

**Open questions:** <!-- questions that would change ratings if answered -->

## Coverage

| Area | Status | Reason |
| ---- | ------ | ------ |
|      |        |        |

<!-- Status: modelled, or set aside (vendored, generated, documentation, out of scope). -->

## System Model

### Components

| Component | Runs as | Evidence |
| --------- | ------- | -------- |
|           |         |          |

### Data Flows and Trust Boundaries

| Flow | From -> to | Data | Channel | Guarantees | Evidence |
| ---- | ---------- | ---- | ------- | ---------- | -------- |
| F-01 |            |      |         |            |          |

### Diagram

```mermaid
flowchart LR
  a["Component"]
```

## Assets and Actors

| Asset | Why it matters | Objective (C, I, A, privacy) |
| ----- | -------------- | ---------------------------- |
|       |                |                              |

| Actor | Prerequisites | Can | Cannot |
| ----- | ------------- | --- | ------ |
|       |               |     |        |

## Threats

| ID     | Element or flow | STRIDE or LINDDUN | OWASP, CWE | Abuse path | Likelihood | Impact | Priority | Treatment |
| ------ | --------------- | ----------------- | ---------- | ---------- | ---------- | ------ | -------- | --------- |
| TM-001 |                 |                   |            |            |            |        |          |           |

<!-- Priority before and after proposed controls, for example "high -> medium". -->

### Attack Trees

<!-- One per critical threat. Mark each leaf with the controls that block it. -->

```text
Goal: <attacker goal>                                      [TM-001]
  OR  <path>
        blocked by C-001, C-002
```

## Controls

| ID    | Control | Threats | Layer | Function | Status | Evidence | ASVS 5.0 | Verification |
| ----- | ------- | ------- | ----- | -------- | ------ | -------- | -------- | ------------ |
| C-001 |         |         |       |          |        |          |          |              |

## Single Points of Failure

| Threat | Rests on | Cheapest second control |
| ------ | -------- | ----------------------- |
|        |          |                         |

## Residual Risk

| Threat | Treatment | Reason | Owner | Review by |
| ------ | --------- | ------ | ----- | --------- |
|        |           |        |       |           |

## Action Plan

<!-- In order: contain exposure, close critical single points of failure, cheap eliminations, then
the rest by priority and effort. -->

| ID      | Action | Closes | Where | Done when | Effort | Risk | Depends on | Status |
| ------- | ------ | ------ | ----- | --------- | ------ | ---- | ---------- | ------ |
| ACT-001 |        |        |       |           |        |      |            | Open   |

## Challenge Log

| Claim checked | How | Result |
| ------------- | --- | ------ |
|               |     |        |
