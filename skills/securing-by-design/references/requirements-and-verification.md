---
ownership: authored
adaptedFrom: https://github.com/agamm/claude-code-owasp/tree/8ac7965caa212b4a850aff8d3df0081ab3fa9eed/.claude/skills/owasp-security
license: MIT
copyright: "2026; the source copyright notice names no holder."
modified: "Adapted the ASVS 5.0 and OWASP Top 10:2025 mapping approach, adding requirement selection and evidence-based control verification. Full terms in ../LICENCE."
---

# Requirements and Verification

Read this when turning controls into requirements and tests, and when choosing the ASVS level an
application should meet.

## Contents

- Choosing an ASVS level
- Mapping controls to ASVS 5.0
- Supply chain: SLSA
- Writing a requirement
- Turning requirements into tests
- When a control cannot be tested

## Choosing an ASVS Level

OWASP ASVS 5.0.0 has three levels, each including the one below:

| Level | ASVS describes it as                                                           | Roughly                |
| ----- | ------------------------------------------------------------------------------ | ---------------------- |
| L1    | The minimum, first-layer defences against common attacks with no preconditions | 20% of requirements    |
| L2    | What most applications should strive for                                       | L1 plus 50%: about 70% |
| L3    | The highest assurance; mostly defence in depth and hard-to-implement controls  | All of them            |

ASVS does not prescribe a level: the owner chooses from the application's risk. Propose one from the
threat model, state the reason, and ask the user to confirm it:

- **L1** for an application with no accounts, or only low-sensitivity data, and limited exposure.
- **L2** for an application that holds personal data, credentials, payment details or other users'
  content, or that more than one tenant uses. This is the default.
- **L3** for an application whose compromise would cause serious harm: financial, health, safety,
  critical infrastructure, or a large concentration of personal data.

An application may need individual L3 requirements without meeting all of L3, where the threat model
shows a critical threat that only an L3 control addresses. Record those individually.

## Mapping Controls to ASVS 5.0

Cite requirements by their ASVS 5.0.0 identifier, with the version: `v5.0.0-8.2.2`, or `V8.2.2`
where the version is stated once for the document. Read the requirement in the [pinned ASVS 5.0.0
source][asvs-csv] before citing it; never cite one from memory, and never map an ASVS 4.0 identifier
onto 5.0, since the chapters were renumbered. If the source cannot be read, cite the chapter only,
such as `V8`, and say that the requirement was not checked. The skill's validator checks that every
cited identifier exists in 5.0.0, from the list in `assets/asvs-5.0.0-requirement-ids.txt`, but not
that it fits the control.

The chapters, as a guide to where a control's requirement will be:

| Chapter | Title                               | Typical controls                                          |
| ------- | ----------------------------------- | --------------------------------------------------------- |
| V1      | Encoding and Sanitization           | Output encoding, injection prevention, safe parsing       |
| V2      | Validation and Business Logic       | Input validation, business rules, anti-automation         |
| V3      | Web Frontend Security               | Browser headers, cookies, origin and frame controls       |
| V4      | API and Web Service                 | HTTP message structure, GraphQL, WebSocket                |
| V5      | File Handling                       | Uploads, storage, downloads, archive handling             |
| V6      | Authentication                      | Passwords, multi-factor, recovery, credential storage     |
| V7      | Session Management                  | Session creation, timeout, termination, federation        |
| V8      | Authorization                       | Object, function and field-level access, tenant isolation |
| V9      | Self-contained Tokens               | Token validation, signing, claims                         |
| V10     | OAuth and OIDC                      | Clients, authorisation servers, resource servers          |
| V11     | Cryptography                        | Inventory, algorithms, hashing, random values, keys       |
| V12     | Secure Communication                | TLS, service-to-service authentication                    |
| V13     | Configuration                       | Backend connections, secret management, leakage           |
| V14     | Data Protection                     | Classification, minimisation, retention, privacy          |
| V15     | Secure Coding and Architecture      | Dependencies, safe architecture, concurrency              |
| V16     | Security Logging and Error Handling | Security events, log protection, failing safely           |
| V17     | WebRTC                              | Media and signalling servers                              |

Many chapters open with documentation requirements: the design decision must be written down before
the implementation can be checked against it. The threat model and control register can hold those
decisions; say which requirement each one satisfies.

ASVS covers the application. Controls in the edge, platform, supply-chain and process layers often
have no ASVS requirement; leave the column empty for those rather than forcing a mapping, and cite
another source where one fits, such as SLSA below or the [NCSC principles][ncsc].

## Supply Chain: SLSA

ASVS deliberately leaves out how the application is built and released. For controls in the supply
chain layer, map to [SLSA 1.2][slsa] (Supply-chain Levels for Software Artifacts) instead. Its Build
track has four levels:

| Level | Name                  | Requires                                                                 | Addresses                                         |
| ----- | --------------------- | ------------------------------------------------------------------------ | ------------------------------------------------- |
| L0    | No guarantees         | Nothing                                                                  | Nothing                                           |
| L1    | Provenance exists     | Provenance recording who built the artefact, how, and from which inputs  | Release mistakes, such as an unreviewed commit    |
| L2    | Hosted build platform | A hosted build platform that generates and signs the provenance          | Tampering after the build                         |
| L3    | Hardened builds       | Isolated builds, with the signing secret out of reach of the build steps | Tampering during the build, including by insiders |

Propose a target level from the threat model, as for ASVS: L2 for most services, L3 where a tampered
artefact would reach many users or a privileged environment. A control such as "verify provenance at
deployment" is the consumer side of the same level: producing provenance protects nothing unless
something checks it. SLSA also has a Source track for the integrity of source history; cite it where
threats to the repository itself, such as an unreviewed push to the release branch, are in scope.

## Writing a Requirement

Each requirement is a single, testable statement tied to the threats it answers:

- **Specific**: names the action, resource and condition. "Only the order's owner and support staff
  can read an order" rather than "orders are protected".
- **Testable**: a test or a check can pass or fail it.
- **Traceable**: lists the threat IDs and control IDs it comes from, and the ASVS requirement it
  meets.
- **Rationale**: one sentence on what goes wrong without it.

## Turning Requirements into Tests

Prefer an automated test that would fail if the control were removed. For each control:

- **Write the abuse case as a negative test.** The attacker's path from the threat model becomes the
  test: a second user requests the first user's order and gets a denial; a forged webhook signature
  is rejected; an oversized upload is refused.
- **Test the boundary, not the helper.** Call the entry point that an attacker would reach, through
  the same middleware, so that the test fails if the check is moved or skipped.
- **Pair every negative test with a positive one**, so that a control that denies everything does
  not pass.
- **Test detection as well as prevention.** Assert that the security event is logged with enough to
  investigate it, and that a secret or personal datum is not.
- **Test failure paths.** Assert that an exception, a timeout or a dependency failure denies access
  rather than granting it.

Use two users, or two tenants, for every authorisation test. A test with one identity cannot show
that one identity is kept out of another's data.

## When a Control Cannot Be Tested

Some controls live outside the code: a network policy, an identity provider's settings, a deployment
approval. Record how each is verified instead, such as configuration as code with a check in CI, a
scripted query of the provider's settings, or a periodic manual review with an owner. If a control
cannot be verified at all, record it as an assumption, not an existing control.

## Sources

- agamm, [`claude-code-owasp` skill][agamm]: the ASVS 5.0 and OWASP Top 10:2025 mapping approach,
  adapted here.
- OWASP, [ASVS 5.0.0][asvs], levels and chapters. ASVS is licensed under CC BY-SA 4.0; this file
  cites its identifiers and summarises its structure, and quotes none of its requirements.
- NCSC, [Secure design principles][ncsc]
- OpenSSF, [SLSA 1.2 specification][slsa] and [Build track levels][slsa-build]
- Garry Tan, [gstack `cso` skill][gstack]: two-user and two-tenant negative tests, followed here.

[agamm]:
  https://github.com/agamm/claude-code-owasp/tree/8ac7965caa212b4a850aff8d3df0081ab3fa9eed/.claude/skills/owasp-security
[asvs]: https://github.com/OWASP/ASVS/tree/v5.0.0/5.0
[asvs-csv]:
  https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv
[ncsc]: https://www.ncsc.gov.uk/collection/cyber-security-design-principles
[slsa]: https://slsa.dev/spec/v1.2/
[slsa-build]: https://slsa.dev/spec/v1.2/build-track-basics
[gstack]: https://github.com/garrytan/gstack/tree/3a64ab8a1f6bfa613546a99522f144ac724771b5/cso
