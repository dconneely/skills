---
ownership: authored
provenance: Original examples and checks; source ideas are cited in sources.md.
---

# Worked examples and review checks

These examples illustrate reasoning, not a mandatory backlog hierarchy or estimate. Names and
references are fictional. The delivery team and product decision-maker must validate the split.

## Contents

- Choosing a split
- System-to-system API: boundaries, acceptance examples, rules and questions, coverage check
- Stories versus tasks
- Complete decomposition example: from evidence to stories, tasks and a coverage map
- Review checks
- Common proposal failures

## Choosing a split

Use these prompts only when useful. They are alternatives to compare, not steps to apply in order. A
missing consumer need calls for clarification, not automatic decomposition.

| Dimension                  | Candidate boundary                                                      | Check before recommending it                                                                         |
| -------------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Operation or lifecycle     | Initial setup, correction, ending or retrieval.                         | Does each part enable a real consumer action, with its mandatory rules intact?                       |
| Scenario or rule variation | One useful case, then additional supported cases.                       | Is the first case complete and safe, rather than a valid-input path with required rejection omitted? |
| Data, target or interface  | One supported format, target type or channel.                           | Are omitted variants explicit, and does the first variant serve an actual need?                      |
| End-to-end workflow        | A minimal complete journey, then richer alternatives.                   | Can it produce an observable useful result without unfinished workflow steps?                        |
| Shared enabling work       | Necessary setup inside the first useful slice, then cheaper variations. | Does the first story include usable behaviour, and are later dependencies explicit?                  |
| Uncertainty                | A bounded investigation before choosing a boundary.                     | What evidence will answer the question, and what decision follows?                                   |

Performance, accessibility, privacy, security and other quality constraints are not automatically
separate later stories. A separately prioritised improvement is possible only where the earlier
slice still meets its mandatory obligations and the team's Definition of Done. Distinguish optional
enhancement from weakening an agreed constraint.

When comparing alternatives, explain the useful feedback, delivery risk, dependencies and source
coverage. Do not convert endpoint counts, acceptance-example counts or affected layers into points
or delivery durations. Existing estimates can be reported as team evidence, not recomputed from
ticket wording.

## System-to-system API

An integration needs to create, amend and retrieve delivery-area records, assign them to depots, and
review both record changes and assignment history.

First separate two concepts:

- Record history: changes to an area's attributes, including previous and updated values.
- Assignment history: which area was assigned to a depot, with effective dates.

Do not merge the histories merely because both mention an area.

### Candidate boundaries

| Candidate outcome      | Possible story                                                                                                           | Illustrative tasks and completion evidence                                                                                                                 |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Make an area available | As the routing integration, create and retrieve an area so it can be referenced in depot assignments.                    | Agree the contract; persist valid records with generated identifiers; verify retrieval and rejection of invalid dates without partial records.             |
| Correct area details   | As the routing integration, amend permitted area details so consumers receive corrected information.                     | Implement partial-update semantics and immutable-field checks; record required audit data; verify valid changes, rejection and unchanged state on failure. |
| Review detail changes  | As the routing integration, retrieve recorded area changes so operations can explain corrections.                        | Return previous and updated values, actor and time; verify ordering, no-change behaviour and read-only access.                                             |
| Set depot coverage     | As the routing integration, assign an area to a depot so routing uses its recorded coverage.                             | Validate references and effective dates; enforce the permitted current-assignment count; verify valid assignment and rejection.                            |
| Change depot coverage  | As the routing integration, replace or end a depot's assignment so its coverage remains accurate.                        | Update assignments atomically; retain history; verify replacement, ending and failure without partial changes.                                             |
| Identify coverage      | As the routing integration, retrieve current or previous depot assignments so consumers can identify coverage over time. | Return current assignment and history as required; distinguish status and dates; verify no-assignment cases and read-only retrieval.                       |

This is not an assertion that six stories are necessary. Creation and retrieval might stand
separately if each serves an independently useful need. Initial assignment and subsequent changes
might combine if small and coherent. Current lookup and history might split for separate consumer
priorities. Explain the choice rather than selecting a target count.

### Acceptance examples

For "Correct area details", suppose the source explicitly makes the identifier and original start
date immutable and requires each change to be audited:

- A valid change to a permitted field is persisted and returned by subsequent retrieval.
- A request to change an immutable field is rejected and leaves the record unchanged.
- An invalid end date rejects the whole change without partial updates.
- A successful change records previous and updated values, actor and time.

Confirm omitted fields, explicit nulls and concurrent-update behaviour with the consumer and
contract; do not invent their semantics.

### Rules, examples and questions

For this fictional example only, suppose rule R1 explicitly permits assignment on either boundary of
an area's validity period. The area is valid from 2026-01-01 to 2026-12-31 inclusive.

| Local label | Starting state and action                                                 | Observable result or unresolved question                                                            |
| ----------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| A1, rule R1 | An existing depot has no assignment. Assign the area starting 2026-01-01. | The assignment is retained with that start date and can be retrieved.                               |
| A2, rule R1 | An existing depot has no assignment. Assign the area starting 2025-12-31. | The request is rejected and no assignment is created.                                               |
| A3, rule R1 | An existing depot has no assignment. Assign the area starting 2026-12-31. | The assignment is retained; an exclusive upper-bound implementation would fail this example.        |
| Q1          | The source says nothing about an area with no end date.                   | Ask how assignment validity is determined; do not insert an answer into agreed acceptance criteria. |

These are local traceability labels, not tracker IDs. The dates illustrate the stated fictional
rule, not a new production requirement. A response-code assertion needs contract evidence; a claim
that the endpoint is "fast" needs an agreed measure, workload and limit rather than an invented
number. Examples test a rule but do not exhaustively specify every valid date.

### Coverage check

| Source behaviour                            | Proposed destination                      | Review result                                                                                 |
| ------------------------------------------- | ----------------------------------------- | --------------------------------------------------------------------------------------------- |
| Create and retrieve a record                | Make an area available                    | Both actions appear in the outcome and completion evidence.                                   |
| Amend permitted fields                      | Correct area details                      | Must not disappear under a title that only says "Create and retrieve".                        |
| Capture audit data on changes               | Correct area details                      | Required when changes are introduced, not deferred until a history screen or endpoint exists. |
| Retrieve detail history                     | Review detail changes                     | Depends on recorded changes being available; identify any missing capture mechanism.          |
| Initial assignment, replacement and ending  | Set depot coverage; change depot coverage | Each lifecycle scenario has a destination.                                                    |
| Retrieve current and historical assignments | Identify coverage                         | Preserve both queries even if the team chooses separate stories.                              |

Real output should also map individual rules and acceptance criteria, not just this summary. Mark
any source behaviour not covered as unresolved or explicitly deferred for approval; a reference to
its ticket is not sufficient evidence of coverage.

## Stories versus tasks

"Create database tables", "Implement endpoint" and "Write tests" can be tasks below a story. Calling
them three stories does not make each a usable increment. Conversely, an API endpoint can itself
deliver a useful consumer capability: assess the product boundary and observable behaviour, not the
presence of a screen.

A story can involve several developers. Technical tasks can depend on one another without
invalidating the parent story's value. Expose unfinished cross-story dependencies rather than
pretending every story can be delivered in any order.

## Complete decomposition example

This original fictional example narrows the scope to correcting area names and explaining those
corrections. It is not a complete implementation of the broader area-management capability above.
All labels below are local references, not tracker IDs.

### Evidence and business need

Suppose the supplied requirements establish the following baseline and obligations. These are
example premises, not discovered facts about any production system.

- B1: Area records, current-record retrieval and caller identity/authorisation already exist. There
  is no correction endpoint or change-history store. Existing areas have no recorded corrections; no
  historical backfill is required.
- R1: An authorised records integration can correct an existing area's name so dispatch staff use
  the right area description. The new name must be non-blank; identifiers and validity dates must
  not change. Rejected requests leave the record unchanged.
- R2: Every accepted correction atomically retains the old and new name, caller identity and time.
  Failure to record this evidence must also leave the area unchanged.
- R3: An authorised support integration can retrieve an area's recorded corrections, newest first,
  so support staff can explain which name changed, by whom and when. An existing area with no
  corrections returns an empty history. Retrieval must not change stored data.
- R4: Callers lacking the applicable permission cannot correct an area or retrieve its history;
  rejection must not change stored data.
- D1: The team's example Definition of Done includes contract and regression checks, integration
  verification against the real persistence mechanism, and updated consumer documentation.

The exact API shape and technical storage design remain negotiable. Missing-record responses and
concurrent-correction semantics need contract agreement; do not invent their acceptance conditions.
The draft below preserves R1-R4, but is not delivery-ready until these questions and team sizing are
resolved.

### Compare boundaries before planning tasks

| Option                                           | Business outcome and INVEST reasoning                                                                                                                                                                    |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| One story for correction and history             | Coherent record-accountability capability, but combines two consumers and verification surfaces. Keep it if the team finds it suitably small; do not assume it is.                                       |
| Separate correction and explanation              | Each supports a distinct business action. Correction retains audit evidence immediately; explanation has an explicit dependency on that storage. This is the draft choice, subject to team confirmation. |
| Separate contract, database and endpoint stories | Components do not deliver the requested business actions alone. Use them as developer tasks, not substitute business stories.                                                                            |

Neither chosen story drops validation or authorisation. Splitting history retrieval does not defer
R2's audit capture. History could instead be required in the same slice if the business needed
immediate self-service explanation before accepting any corrections; that is a scope decision, not
something to infer from the entity name.

### S1: Correct the area name used by dispatch

**Need:** The records integration can correct an area's name so dispatch staff receive the right
description through existing current-record retrieval.

**Acceptance:** Each example below traces to the supplied fictional requirements.

- S1-A1 (R1, R2): Given an existing area and an authorised caller, a non-blank name correction is
  visible through current-record retrieval; identifier and validity dates are unchanged. Old/new
  names, caller and time are retained in the same transaction.
- S1-A2 (R1): A blank name or attempted identifier/date change is rejected without changing the
  area.
- S1-A3 (R2): If retaining the correction evidence fails, neither the name nor a partial history
  entry is committed.
- S1-A4 (R4): A caller without correction permission is rejected without changing stored data.

**Provisional developer tasks:** These are implementation choices for developer review.

- **S1-T1: Define the correction contract and examples.** Supports S1-A1 to S1-A4 and D1.
  Completion: contract covers permitted changes, rejection and atomicity; resolve missing-record and
  concurrent-update questions before finalising affected semantics. Prerequisite: agreement on those
  business/contract questions.
- **S1-T2: Store correction evidence and implement the atomic change.** Supports S1-A1 to S1-A4.
  Completion: persistence migration and correction path retain the required evidence, enforce
  permitted-field and caller checks, and roll back both writes on failure. Prerequisites: S1-T1 and
  B1's existing identity/authorisation facilities.
- **S1-T3: Verify correction behaviour and document consumer use.** Supports S1-A1 to S1-A4 and D1.
  Completion: contract/regression checks and real-persistence integration checks cover success,
  forbidden changes, denied permission and forced evidence-write failure; documentation matches the
  agreed contract. Prerequisites: S1-T1 and S1-T2 for final integrated verification; test design can
  start earlier.

### S2: Explain recorded area-name corrections

**Need:** The support integration can retrieve recorded corrections so support staff can explain
which name changed, by whom and when.

- S2-A1 (R2, R3): Given retained corrections and an authorised caller, retrieval returns old/new
  names, caller and time, newest first, without modifying stored data.
- S2-A2 (R3): For an existing area with no retained corrections, retrieval returns an empty history
  without modifying stored data.
- S2-A3 (R4): A caller without history permission is rejected without changing stored data.

**Provisional developer tasks:**

- **S2-T1: Define the history contract and examples.** Supports S2-A1 to S2-A3 and D1. Completion:
  agree fields, ordering, empty-history and permission behaviour, resolving the missing-record
  question. Prerequisite: agreement on that contract question.
- **S2-T2: Implement authorised read-only history retrieval.** Supports S2-A1 to S2-A3. Completion:
  query and response mapping expose the agreed evidence and ordering, enforce caller permission and
  make no data changes. Prerequisites: S2-T1, B1 and S1-T2's storage/schema.
- **S2-T3: Verify history behaviour and document consumer use.** Supports S2-A1 to S2-A3 and D1.
  Completion: contract/regression and real-persistence integration checks cover multiple
  corrections, no corrections, denied access and unchanged stored state; consumer documentation
  matches the agreed contract. Prerequisites: S2-T2 and the shared schema; stored test fixtures
  supply history without requiring the unfinished correction endpoint.

### INVEST review and feedback into scope

| Criterion   | S1 evidence or concern                                                                                                                      | S2 evidence or concern                                                                                                                                            |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Independent | Existing retrieval and caller controls are B1 prerequisites, not new stories. S1 does not depend on S2: audit recording is internal to S1.  | Not fully independent: S1-T2 supplies storage. Seeded fixtures permit isolated verification after that schema exists; they do not remove the delivery dependency. |
| Negotiable  | R1/R2/R4 are fixed for this example; contract details and task grouping remain open to agreement.                                           | R3/R4 fix observable behaviour; query and mapping choices remain developer decisions.                                                                             |
| Valuable    | Dispatch receives corrected descriptions, not merely a new endpoint or table.                                                               | Support can explain recorded corrections; useful release timing depends on real records being available.                                                          |
| Estimable   | Missing-record and concurrency questions affect implementation and verification. Resolve them before asking the team to size affected work. | Contract questions and shared-storage design affect sizing. Do not infer an estimate from the three listed tasks.                                                 |
| Small       | Unconfirmed until developers assess the correction, schema and failure-verification work together.                                          | Narrower query scope is not proof of size; team confirmation is still needed.                                                                                     |
| Testable    | S1-A1 to S1-A4 define observable success and rejection, including rollback; unresolved semantics remain explicit.                           | S2-A1 to S2-A3 cover contents, ordering, empty history, permissions and unchanged state; missing-record semantics remain open.                                    |

If S1-T2 exposes several storage dependencies or a substantial migration, return to the story
boundary. Consider a smaller useful correction scope only with business agreement; do not move
mandatory evidence capture into a later story or hide the work under more tasks. A specific
storage-feasibility unknown may justify a bounded investigation with a decision to enable.

Locate the shared history schema once in S1-T2. S2 consumes it instead of creating another storage
task. S2 contract work can proceed independently, but delivery needs that schema, and useful
production history needs recorded corrections. Independent test data is not independent release.

### Source-to-story-to-task coverage

| Obligation                                                                               | Story acceptance                                      | Implementation and verification path                             |
| ---------------------------------------------------------------------------------------- | ----------------------------------------------------- | ---------------------------------------------------------------- |
| R1: Correct name, preserve immutable fields, reject blank/forbidden changes              | S1-A1, S1-A2                                          | S1-T1 contract, S1-T2 change path, S1-T3 checks                  |
| R2: Atomic evidence capture, with no partial writes                                      | S1-A1, S1-A3                                          | S1-T2 persistence and transaction, S1-T3 success/failure checks  |
| R3: Ordered, read-only retrieval and empty history                                       | S2-A1, S2-A2                                          | S2-T1 contract, S2-T2 query, S2-T3 checks                        |
| R4: Enforce permissions without data changes on rejection                                | S1-A4, S2-A3                                          | S1-T2/S2-T2 caller checks, S1-T3/S2-T3 verification              |
| D1: Contract/regression checks, real-persistence verification and consumer documentation | Shared Done obligation, not a separate business story | S1-T1/S2-T1 contracts and S1-T3/S2-T3 verification/documentation |

The table permits many-to-many links. No task exists solely to make the breakdown look complete, and
all tasks support acceptance or D1. It is a proposed coverage plan, not proof of implementation or
exhaustive test coverage. Completing the task list does not itself establish acceptance.

**Decisions needed:** Product and consumer representatives must resolve missing-record and
concurrency rules and confirm that separate explanation delivery is acceptable. Developers must
review storage feasibility, task grouping and story size. Named owners and review dates remain for
agreement; no estimates or deadlines are implied by this example.

## Review checks

Use these as manual checks when authoring or reviewing a proposal, not as proof of model behaviour.

- Given create, amend and view requirements, does every action survive regrouping?
- Given a consumer API without a UI, does the proposed increment deliver an observable consumer
  capability without inventing a human persona or a frontend dependency?
- Given an oversized assignment story, can the team compare initial assignment, replacement, ending
  or target variations without dropping mandatory date and integrity rules?
- Given a narrow, already useful CRUD story, does the proposal allow keeping it unchanged?
- Given incomplete source material, does the output mark missing evidence and avoid claiming
  coverage, readiness, story points or a delivery duration?
- Given a requested two-story illustration, does the output disclose any omitted scope instead of
  silently compressing all requirements into oversized items?
- Given required audit retention, does capture remain in mutation work even when history retrieval
  is separately prioritised?
- Given a bug, reliability improvement or research need, does it avoid artificial user-story wording
  while retaining the problem, intended result and verification?
- Given an INVEST-reviewed story, do its developer tasks identify acceptance/Done contributions,
  completion evidence and actual prerequisites without being required to deliver standalone value?
- Given shared enabling work or independent test fixtures, does the proposal retain actual delivery
  dependencies and avoid duplicated implementation?
- Given an unexpectedly large task plan, does it reopen the story boundary instead of claiming that
  further task subdivision makes the story Small?

Behavioural evaluation needs separately agreed prompts, expected outcomes and execution scope. Do
not start agent runs or access live trackers just to perform these checks.

## Common proposal failures

| Failure                                                                                  | Correction                                                                                       |
| ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| A merged title cites amendment requirements but describes only creation.                 | Map amendment behaviour and its rules to a named destination and acceptance evidence.            |
| A consumer API is dismissed as "backend only".                                           | Evaluate value at the actual product boundary, not the presence of a UI.                         |
| Success criteria introduce an unrequested response time or status code.                  | Cite the contract or mark the condition as a proposal needing agreement.                         |
| A deferred requirement is presented as approved scope reduction.                         | Record who approved it and the source, or label it proposed.                                     |
| A question is listed without saying what its answer affects.                             | Connect it to the boundary, rule or ordering decision; identify the responsible role when known. |
| A flag or migration is treated as an implementation detail with no delivery consequence. | Include necessary compatibility, consumer coordination, verification and recovery work.          |
| INVEST is a row of passes based only on polished wording.                                | Report supported concerns and unknowns, leaving size and feasibility to the team.                |
