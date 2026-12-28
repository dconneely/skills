---
ownership: authored
adaptedFrom:
  - https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-threat-model
  - https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
  - https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/security-and-hardening
license: Apache-2.0 AND MIT
copyright:
  - "The OpenAI skill states no copyright holder; its licence retains an unfilled copyright template."
  - "GitHub, Inc."
  - "2025 Addy Osmani"
modified: "Adapted the control categories, phrasing patterns, treatment types and layered hardening guidance, adding explicit independence criteria and control records. Full terms in ../LICENCE."
---

# Defence in Depth

Read this when deciding what to do about threats, step 5 of the skill, and when reviewing whether a
design has layered controls.

## Contents

- Treatment options
- Control functions and layers
- The two-control rule
- Attack trees for critical threats
- The independence test
- Design principles to check against
- The control register

## Treatment Options

Every threat gets one treatment, recorded with the reason:

| Treatment | Meaning                                                                   | Record                                   |
| --------- | ------------------------------------------------------------------------- | ---------------------------------------- |
| Eliminate | Change the design so the threat no longer exists                          | The design change                        |
| Mitigate  | Add or rely on controls that reduce likelihood or impact                  | The controls, existing or proposed       |
| Transfer  | Make another party responsible, such as an operator, a provider or a user | Who, and how they are told               |
| Accept    | Keep the risk as it is                                                    | The reason, the owner, and a review date |

Prefer them in that order. Eliminating a threat is cheaper to keep than any control: drop the field,
remove the endpoint, narrow the privilege, or move the work to a component that cannot reach the
asset. A transferred threat is still in the model: record what the other party must do, and treat
their failure to do it as an assumption.

## Control Functions and Layers

Describe each control by its **function**, what it does about the threat, and its **layer**, where
it sits.

Functions:

- **Prevent** - stops the attack: authentication, authorisation, validation, parameterised queries,
  isolation, encryption.
- **Detect** - notices the attack or its effects: audit logging of security events, alerts on
  anomalies, integrity checks, canary records.
- **Limit** - reduces what a successful attack gains: least privilege, tenant isolation, rate and
  size limits, short-lived credentials, segmentation, data minimisation.
- **Recover** - restores a good state: revocation and rotation, backups that are tested, rollback,
  an incident runbook.

Layers, from outside in:

- **Edge** - network exposure, gateway, web application firewall, rate limiting at ingress.
- **Identity** - authentication, sessions and tokens, service identity.
- **Application** - authorisation, validation, output encoding, business rules.
- **Data** - encryption, row-level security, field-level access, retention and deletion.
- **Platform** - runtime isolation, operating-system and container privileges, secrets storage.
- **Supply chain** - dependency, build and release integrity.
- **Process** - change review, monitoring, incident response.

## The Two-Control Rule

Every threat rated high or critical has at least two independent controls:

- at least one that **prevents** it; and
- at least one that **detects** it, **limits** its damage, or supports **recovery** from it.

Controls in different layers are more likely to be independent, but a different layer is not proof
of independence. Apply the test below.

A high or critical threat that has fewer than two independent controls goes in the single points of
failure section, with the control it rests on and the cheapest second control that would satisfy the
rule. That is the most useful list the threat model produces: it shows where one bug, one
misconfiguration or one stolen credential is enough.

Threats rated medium or low do not need two controls, but record any that they have; a control
counted for one threat often covers others.

## Attack Trees for Critical Threats

A threat often has more than one path to its goal, and two controls on the obvious path leave the
others open. For each threat rated critical, and for any high threat with more than one entry point,
draw an attack tree:

- The root is the attacker's goal, such as "read another tenant's invoices".
- Each child is a way to reach its parent. Children joined by OR are alternatives; children joined
  by AND must all succeed.
- Each leaf is a concrete step that an actor from the threat model can take.

Then mark each leaf with the controls that block it. The goal is reachable if any OR branch, or all
of an AND branch, is unblocked. The two-control rule holds only if every path from a leaf to the
root passes through at least two independent controls, at least one of which prevents it. A
detective or limiting control, such as an alert on bulk reads, may count on several paths at once. A
path with one control is a single point of failure even when the threat as a whole looks well
defended.

Write the tree as an indented list under the threat, so it can be reviewed in a diff:

```text
Goal: read another tenant's invoices                       [TM-004]
  OR  Request an invoice by ID through the API
        blocked by C-003 (owner check in query), C-007 (tenant filter in data layer)
  OR  Download an invoice PDF from object storage
        blocked by C-009 (signed URLs, 5 minutes)        <- one control: single point of failure
  OR  Read invoices from a database backup
        AND  Obtain backup access
        AND  Decrypt the backup
        blocked by C-011 (backup encryption), C-012 (backup bucket policy)
```

Revisit the tree when a new entry point, data copy or integration appears: a new path is a new way
round existing controls.

## The Independence Test

Two controls are independent only if none of these defeats both at once:

- **One code path.** Both checks run in the same function, middleware or library, so one bypass, one
  bug or one skipped call disables both.
- **One configuration.** Both are switched by the same flag, file or environment, so one mistake
  turns both off.
- **One credential or identity.** Both trust the same key, token or role, so its theft passes both.
- **One assumption.** Both rely on the same unverified fact, such as "this endpoint is internal" or
  "the client validated the value".
- **One supplier.** Both come from the same third party, whose compromise or outage removes both.
- **One owner.** One person or team can change both without review.

For each pair, name the failure that would defeat one and say why it does not defeat the other. If
you cannot, count them as one control.

## Design Principles to Check Against

Use these as review questions for the design as a whole. A "no" is a finding to record against the
relevant elements, not a threat in itself.

From Saltzer and Schroeder:

- **Economy of mechanism** - is each security mechanism small and simple enough to review?
- **Fail-safe defaults** - is access denied unless explicitly granted, and does every error path
  deny?
- **Complete mediation** - is every access to every protected object checked, not just the first?
- **Open design** - does security still hold if the design is public, with only keys secret?
- **Separation of privilege** - do sensitive actions need more than one condition or party?
- **Least privilege** - does each component, user and credential hold only what its task needs?
- **Least common mechanism** - are mechanisms shared between users or tenants kept to a minimum?
- **Psychological acceptability** - is the secure way the easy way for users and developers?

From the NCSC secure design principles:

- **Establish the context** - are all components, dependencies and their owners known?
- **Make compromise difficult** - is the attack surface small, and is all external input validated
  where it enters?
- **Make disruption difficult** - can it absorb load and the failure of a dependency?
- **Make compromise detection easier** - would an attack leave a record that someone sees?
- **Reduce the impact of compromise** - is the blast radius of any one compromised component
  bounded?

Secure by default is the question across all of them: if a developer or operator uses the system or
an API in the obvious way, is the result secure? A dangerous option that is off by default but easy
to turn on, or a check that a caller can forget, is a single point of failure in waiting.

## The Control Register

Record each control once, and refer to it by ID from every threat it addresses:

| Field        | Content                                                              |
| ------------ | -------------------------------------------------------------------- |
| ID           | Stable, such as `C-001`                                              |
| Control      | What it does, specifically: where, on what, against what             |
| Threats      | The threat IDs it addresses                                          |
| Function     | Prevent, detect, limit or recover                                    |
| Layer        | Edge, identity, application, data, platform, supply chain or process |
| Status       | Existing, proposed, or accepted gap                                  |
| Evidence     | Repository path, symbol or configuration key, for an existing one    |
| Requirement  | The ASVS 5.0 requirement it meets, where one applies                 |
| Verification | The test or check that proves it is present and working              |

Phrase controls so they can be checked: "Require an authorisation check for `refund` on the order's
owner in `OrderService.refund`" rather than "check permissions"; "Rate limit `/login` by account and
by source address" rather than "add rate limiting".

## Sources

- Addy Osmani, [`security-and-hardening` skill][addy]: the threat-model-first approach and the
  layered hardening controls, adapted here.
- GitHub, [`threat-model-analyst` skill][github-tm]: treatment types, adapted here.
- OpenAI, [`security-threat-model` skill][openai-tm]: control categories and phrasing patterns,
  adapted here.
- NCSC, [Secure design principles][ncsc]
- Bruce Schneier, [Attack Trees][attack-trees], Dr. Dobb's Journal, December 1999
- Trail of Bits, [`sharp-edges` skill][sharp-edges]: whether the obvious use of an API or option is
  the secure one, followed here.
- Saltzer and Schroeder, [The Protection of Information in Computer Systems][saltzer] (1975)
- OWASP, [Threat Modeling Process][owasp-tm-process]

[addy]:
  https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/security-and-hardening
[github-tm]:
  https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
[openai-tm]:
  https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-threat-model
[ncsc]: https://www.ncsc.gov.uk/collection/cyber-security-design-principles
[saltzer]:
  https://web.archive.org/web/20261130080459/https://www.cs.virginia.edu/~evans/cs551/saltzer/
[attack-trees]: https://www.schneier.com/academic/archives/1999/12/attack_trees.html
[owasp-tm-process]: https://owasp.org/www-community/Threat_Modeling_Process
[sharp-edges]:
  https://github.com/trailofbits/skills/tree/5c99c03fb8a9ea568432ecbcba5d86e9f4ac2bf0/plugins/sharp-edges/skills/sharp-edges
