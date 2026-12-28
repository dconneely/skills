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
modified: "Adapted evidence anchors, attacker non-capabilities, assumption checks, diagram rules, element types, STRIDE scope and untrusted model context into a combined security and privacy modelling procedure. Full terms in ../LICENCE."
---

# Threat Modelling

Read this when building or extending a threat model: steps 2 and 4 of the skill.

## Contents

- Building the system model
- The data-flow diagram
- Assets and actors
- STRIDE per element
- Abuse cases
- LINDDUN for personal data
- AI models and agents
- Rating threats

## Building the System Model

Work from evidence. Read the repository, or the design document, for:

- **How it runs**: server, worker, command-line tool, library, desktop or mobile app, and its entry
  points (`main`, route tables, handlers, message consumers, scheduled jobs).
- **Where input enters**: network listeners and routes, RPC handlers, queue consumers, webhooks,
  file and archive parsers, uploads, command-line arguments, environment variables, configuration
  files, and model output.
- **What it talks to**: databases, caches, queues, object stores, third-party APIs, identity
  providers, other internal services, and the model provider.
- **What protects it**: authentication, session or token handling, authorisation checks, validation
  and schema enforcement, encryption, sandboxing, rate limits, and logging. Note where each is
  enforced; it is often central, in middleware or a gateway, rather than per route.
- **How it is built and released**: pipelines, dependency management, artefact signing and
  publishing, and who can change each.

Record a component only if it crosses a trust boundary, holds or moves an asset, or enforces a
control. Infrastructure that the system relies on, such as a service mesh, secrets manager or policy
engine, is a control to record, with the configuration that shows it is active.

For each trust boundary, record the source and destination, the data that crosses it, the channel
(HTTP, gRPC, IPC, file, database, queue), and the guarantees on it: authentication, encryption,
origin or signature checks, validation, and rate limits. A boundary exists wherever the level of
trust changes: the internet edge, between tenants, between a process and the operating system,
between a service and its data store, between the application and a third party, and between the
application and code or content it did not write, including dependencies, plugins and model output.

## The Data-Flow Diagram

Draw one compact Mermaid flowchart of the components, data stores, external entities and trust
boundaries. Keep to a subset that renders everywhere:

- `flowchart LR` or `flowchart TD`, and only `-->` arrows.
- Node IDs of letters, digits and underscores, with quoted labels: `api["API server"]`.
- Data stores as `db[("Orders database")]`; external entities as plain nodes.
- One `subgraph` per trust zone, with a quoted label.
- Edge labels as plain words, `-->|orders|`, without brackets or quotes.
- No `title`, no `style`, and no paths or URLs in labels; put detail in the prose.

```mermaid
flowchart LR
  user["Customer browser"]
  subgraph edge["Internet edge"]
    gw["API gateway"]
  end
  subgraph app["Application zone"]
    api["Orders API"]
    worker["Fulfilment worker"]
  end
  subgraph data["Data zone"]
    db[("Orders database")]
    q[("Job queue")]
  end
  pay["Payment provider"]
  user -->|orders| gw
  gw -->|authenticated requests| api
  api -->|order records| db
  api -->|jobs| q
  q -->|jobs| worker
  worker -->|charges| pay
```

## Assets and Actors

**Assets** are what an attacker wants or what the owner cannot afford to lose. For each, state why
it matters and its security objective: confidentiality, integrity, availability, or privacy. Typical
assets: personal data and user content; credentials, sessions and tokens; signing and encryption
keys; authorisation state such as roles and policies; integrity-critical records such as money,
orders and audit logs; configuration; source code and build artefacts; model weights and prompts;
and availability-critical resources such as queues and compute budgets.

**Actors** are the threat sources. For each, state what they can reach and do, and what they cannot.
Use prerequisites from this list, so that ratings are consistent:

| Prerequisite                  | Meaning                                                      |
| ----------------------------- | ------------------------------------------------------------ |
| None                          | Anyone who can reach the entry point, with no account        |
| Authenticated user            | Holds a normal account                                       |
| Privileged user               | Holds an administrator or operator role                      |
| Other tenant                  | Holds an account in a different tenant of the same system    |
| Internal network              | Can reach services not exposed to the internet               |
| Local process                 | Can run code on the same host                                |
| Supplier                      | Controls a dependency, third-party service or model provider |
| Insider                       | Developer or operator with legitimate access                 |
| Compromise of `<component>`   | Already controls another named component                     |
| Combination such as `A` + `B` | Needs every listed prerequisite                              |

An actor is a source of threats, not a target: give STRIDE to the elements they reach, not to the
actor.

## STRIDE per Element

Apply each category to each element and boundary crossing. Not every category applies to every
element type; the table shows which do.

| Category               | Property violated | Applies to                         | Question                                               |
| ---------------------- | ----------------- | ---------------------------------- | ------------------------------------------------------ |
| Spoofing               | Authenticity      | Processes, external entities       | Can someone act as another user, service or component? |
| Tampering              | Integrity         | Processes, data stores, data flows | Can data or code be changed without authority?         |
| Repudiation            | Accountability    | Processes, external entities, logs | Can someone deny an action because nothing records it? |
| Information disclosure | Confidentiality   | Processes, data stores, data flows | Can data reach someone not entitled to it?             |
| Denial of service      | Availability      | Processes, data stores, data flows | Can the element be exhausted, blocked or crashed?      |
| Elevation of privilege | Authorisation     | Processes                          | Can someone gain a capability they were not given?     |

External services the system depends on, such as a database or identity provider, are elements too:
model the threats to the system through them.

For each element, record either a threat or the reason a category does not apply. A blank is not an
answer. Merge threats that share a root cause and a treatment; keep the list short and specific
rather than long and generic.

## Abuse Cases

STRIDE finds threats to elements. Abuse cases find threats to the business: for each feature, ask
how a legitimate user could misuse it, or how an attacker could chain steps across features.
Examples: buying at a price set in the client, replaying a refund, enumerating other users through a
password reset, exhausting a paid quota, or racing two requests past a single-use check. Write each
as a numbered path from the attacker's goal, through the steps, to the impact, and record it as a
threat like any other.

## LINDDUN for Personal Data

Wherever personal data is collected, stored, processed or shared, apply the seven LINDDUN threat
types to the elements and flows that handle it:

| Threat type                       | Question                                                                            |
| --------------------------------- | ----------------------------------------------------------------------------------- |
| Linking                           | Can data items or actions be connected to learn more about a person or group?       |
| Identifying                       | Can a person be identified from data that was meant not to identify them?           |
| Non-repudiation                   | Is a person bound to an action they should be able to deny, such as a vote?         |
| Detecting                         | Can someone infer a person's involvement just by observing that data exists?        |
| Data disclosure                   | Is more personal data collected, kept, processed or shared than the purpose needs?  |
| Unawareness and unintervenability | Are people uninformed about, or unable to control, how their data is processed?     |
| Non-compliance                    | Does processing fall short of law, policy or the organisation's own data practices? |

Non-repudiation is a privacy threat in LINDDUN and a security property in STRIDE. Where the two
conflict, as with audit logging of personal actions, record both and state which wins and why.

Typical treatments: collect less, aggregate or pseudonymise, separate identifiers from content, set
retention and deletion that reach backups, caches and analytics, and give people notice and control.
Map the result to the data-protection requirements in ASVS chapter V14.

## AI Models and Agents

Treat a model as a component whose output is untrusted input, and whose context is an attack
surface:

- Anything that enters the context window, such as user messages, retrieved documents, web pages,
  tool results and repository files, can carry instructions: prompt injection (LLM01:2025), direct
  or indirect. Instruction-following is not a trust boundary; the boundary is the code that decides
  what the model's output may cause.
- Model output that reaches a shell, a query, a file path, the DOM or another tool is a data flow
  across a boundary, and needs the same validation as any other untrusted input.
- An agent's tools are its privileges. Model each tool as a capability with an owner, a scope, and a
  confirmation rule, and apply elevation of privilege to the agent as a process.
- Secrets, other tenants' data and the full system prompt in the context are information disclosure
  threats.
- Unbounded loops, tokens and paid calls are denial of service and cost threats.

Check coverage against the LLM and agentic lists in [owasp-categories.md](owasp-categories.md).

For a system of several agents, or one agent with memory, retrieval and many tools, also walk the
layers of the Cloud Security Alliance's [MAESTRO][maestro] framework: foundation models, data
operations, agent frameworks, deployment and infrastructure, evaluation and observability, security
and compliance, and the agent ecosystem. Its value is in threats that cross layers, such as a
compromised container that poisons an agent's data store, which per-element STRIDE can miss because
each step looks local. Record each such threat as an abuse path across the elements it touches.

## Rating Threats

Rate likelihood and impact as low, medium or high, each with one sentence of reasoning:

- **Likelihood** follows from the actor's prerequisites, the exposure of the entry point, how much
  skill or luck the attack needs, and the existing controls.
- **Impact** follows from the asset and objective affected, how many users or tenants it reaches,
  and whether it can be reversed.

Then set priority from both:

| Likelihood \ Impact | Low    | Medium | High     |
| ------------------- | ------ | ------ | -------- |
| High                | medium | high   | critical |
| Medium              | low    | medium | high     |
| Low                 | low    | low    | medium   |

Before rating, write a short calibration for this system: two or three examples of what counts as
critical, high, medium and low here. Rate the threat before proposed controls, and record the rating
after them separately, so the effect of each control is visible. State which assumptions most affect
the ratings. Do not use DREAD for this, and do not give a threat a CVSS score; see
[rating-schemes.md](rating-schemes.md) for why, and for working alongside a team that uses either.

## Sources

- OpenAI, [`security-threat-model` skill][openai-tm]: evidence anchors, attacker non-capabilities,
  the assumption check-in, and the diagram subset, adapted here.
- GitHub, [`threat-model-analyst` skill][github-tm]: element types and STRIDE scope, and
  prerequisite categories, adapted here.
- Addy Osmani, [`security-and-hardening` skill][addy]: model output and context as untrusted input
  in AI and LLM features, adapted here.
- Microsoft, [STRIDE threats][stride]
- KU Leuven DistriNet, [LINDDUN threat types][linddun-types]
- OWASP, [Threat Modeling Cheat Sheet][owasp-tm]
- OWASP, [Top 10 for LLM Applications][llm-top10]
- Cloud Security Alliance, [MAESTRO agentic AI threat modelling framework][maestro]

[openai-tm]:
  https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-threat-model
[github-tm]:
  https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
[stride]: https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats
[linddun-types]: https://linddun.org/threat-types/
[owasp-tm]: https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html
[llm-top10]: https://genai.owasp.org/llm-top-10/
[maestro]:
  https://cloudsecurityalliance.org/blog/2025/02/06/agentic-ai-threat-modeling-framework-maestro
[addy]:
  https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/security-and-hardening
