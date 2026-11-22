# What public skills show for backlog refinement

**Confidence:** medium - each of the 50 skill files was read at a pinned revision, but whether a
practice improves refinement is judged against primary Agile guidance, not measured.

## Finding

As of 2026-10-19, a content review of 50 public backlog-refinement and adjacent skill files across
six GitHub repositories supported keeping
[`refining-backlog-items`](../../skills/refining-backlog-items/SKILL.md) focused on
refinement rather than expanding it into a broad product-management suite. The skill's existing
treatment of API consumers, behaviour-level traceability, mandatory safeguards and team-confirmed
sizing already addressed the main failure modes in the reviewed instructions; the survey supplied
concrete splitting prompts, acceptance-writing steps, evidence-status labels, decision-impact
fields, delivery-safety prompts and fallback guidance. Read the skill for its current guidance.

The [source attribution and licence register](#public-skill-attribution-and-terms) below records
repository attribution, verified licence texts and reuse boundaries. No third-party skill text or
supporting assets are bundled. This is an assessment of written coverage, not a league table or
proof of model performance.

| Finding                                                                            | Supporting entries                                                     | Treatment in the skill                                                                                                            |
| ---------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Split choices need more concrete prompts when a drafter is stuck.                  | 2, 5, 34, 38, 48                                                       | Optional dimension menu and explicit permission not to split; missing value calls for clarification first.                        |
| Acceptance guidance needs concrete states, results and applicable case categories. | 14, 22, 23, 37, 49                                                     | Explicit procedure, locally labelled examples and a fictional date-boundary example; no invented thresholds or scenario quotas.   |
| Unknowns need distinguishable status and a resolution path.                        | 7, 17, 19, 28, 30, 32                                                  | Agreed requirement, assumption, proposal and question labels, tied to sources or missing evidence rather than confidence guesses. |
| Open decisions need to say what changes depending on the answer.                   | 20, 24, 25, 36                                                         | Decision impact, known accountable role and agreed review date, with missing ownership explicitly for agreement.                  |
| A useful slice can still need migration, compatibility or release work.            | 40, 48                                                                 | Proportionate delivery-safety prompts without absorbing detailed rollout planning or treating a flag as proof of completion.      |
| Acceptance is not evidence that the intended benefit occurred.                     | 6, 27                                                                  | Optional feedback or existing-measure prompt; no manufactured metric or mandatory instrumentation.                                |
| Source coverage needs a reverse check as well as an omission check.                | Target's traceability principle; 22 and 28 inform evidence discipline. | Check that proposed criteria have a source or a proposal label, and that deferral/exclusion is proposed or approved explicitly.   |
| Unavailable companion skills should not prevent a bounded draft.                   | 30                                                                     | Draft from supplied evidence and disclose retrieval or formatting limits; do not guess commands or missing requirements.          |

### Business stories followed by developer tasks

Of the 50 files, 16 were direct comparators and 34 were adjacent. Mentioning INVEST or journey-map
"tasks" did not establish a complete method connecting business stories to implementation tasks.

| Focused finding                                                                           | Supporting comparison evidence                                                                                                                                          | Guidance in the skill                                                                                                                                                                   |
| ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Business goals must define story boundaries before technical work is enumerated.          | 1, 5, 11 and 21 describe value and user goals; 34 offers splitting choices.                                                                                             | Two-level procedure with explicit consumer benefit; INVEST concerns lead to boundary or evidence decisions.                                                                             |
| INVEST should not require each implementation task to be independently business-valuable. | 38 includes task breakdown but also prescriptive sizing; 48 distinguishes technical tasks from useful slices. Wake's primary guidance distinguishes stories from tasks. | Technical tasks can have dependencies and no standalone value; developers retain control of the plan.                                                                                   |
| Acceptance must connect to both implementation and verification contributions.            | 22 and 49 supply observable acceptance mechanisms; 48 grounds technical impact. These main files do not establish the complete traceability chain used here.            | Original many-to-many source, story, acceptance and task coverage, with completion evidence and actual prerequisites.                                                                   |
| Task discoveries must feed back into INVEST rather than hide oversized stories.           | Splitting alternatives in 5, 34 and 48 inform boundary choices, not automatic sizing.                                                                                   | Reopen scope, unknowns and coupling when task planning exposes them; keep shared enabling work once and visible.                                                                        |
| A complete example must distinguish business value, test isolation and delivery order.    | Mapping files 3, 4 and 35 concern journeys; dependency and test guidance in 36 and 37 concern adjacent disciplines.                                                     | Original fictional example compares boundaries, assesses all six INVEST criteria, nests developer tasks and retains the shared-schema delivery dependency despite independent fixtures. |

The detailed example and coverage mechanism are original synthesis, not copied from a comparator or
evidence of a measured advantage over it. See
[story-to-task provenance](#story-to-task-guidance-and-example-provenance) below for conceptual
attribution and the unchanged upstream licensing boundaries.

## Evidence

### Selection and limits

Selection took place on 2026-10-19 using GitHub repository searches for product-management and Agile
skills together with the [SkillsMP backlog-refinement listing][skillsmp] and the [LobeHub
backlog-refinement listing][lobehub]. Catalogue descriptions are discovery aids, not evidence of
upstream licences or practice quality. [Ethanwithtech/AI-Product-Manager-Agent:
user-story-splitting][splitting] was also reviewed as an additional reference: it offers split
examples and coverage reasoning, but multiple acceptance scenarios, shared benefits or dependencies
do not alone prove a bad story, and file count across related repositories is not evidence of
independent consensus. Selection favoured direct story-writing, slicing, acceptance and refinement
skills, then adjacent requirements, risk and delivery skills that could expose missing refinement
practices. Generic coding, marketing, career and installation skills were excluded.

The set comprised 10 files from `deanpeters/Product-Manager-Skills`, 10 from `phuryn/pm-skills`, 12
from `product-on-purpose/pm-skills`, eight from `borghei/Claude-Skills`, six from
`aj-geddes/useful-ai-prompts` and four from `a53ali/ai-dev`. Each numbered entry below is a distinct
`SKILL.md`, linked to its exact 40-character Git revision. Repository popularity helped discover
candidates but did not determine quality or list order. No authoritative "top 50" ranking is
claimed.

This was a purposive sample from six repositories, not 50 independent projects or a representative
survey of every skill catalogue. Direct comparators concerned stories, refinement or acceptance;
adjacent comparators covered a related part of delivery and were judged only on relevant mechanisms.
Only the 50 main instruction files were reviewed; no upstream tools were executed and no comparative
model runs, triggering trials, live tracker changes or private-requirement uploads were run.

### Review rubric

Each file was assessed on the applicable dimensions below, recording a concrete mechanism, its
limitation and the response in the skill rather than an aggregate quality score.

| Dimension              | Evidence sought                                                                               |
| ---------------------- | --------------------------------------------------------------------------------------------- |
| Grounding              | Actual requirements, source references, explicit assumptions, missing evidence and conflicts. |
| Value                  | Identified consumer, observable outcome and reason the change matters.                        |
| Slicing and coverage   | Useful alternatives, retained rules and an explicit destination for every source obligation.  |
| Acceptance             | Observable success and applicable rejection, boundary, permission and lifecycle examples.     |
| Dependencies and risk  | Real prerequisites, uncertainty, sequencing and safe delivery constraints.                    |
| Team judgement         | No invented estimates, universal sizing quotas or automatic readiness certification.          |
| Usability              | Appropriate output detail, reusable structure and tasks subordinate to outcomes.              |
| Safety and attribution | Bounded tool use, authorised mutations and accurate provenance and licence boundaries.        |

### Individual comparisons

An instruction can supply a useful mechanism while making claims that were not adopted. "Retain"
means the skill already covered the point on 2026-10-19; "add" identifies an explicit treatment
added from the review; "omit" rejects the prescription, not the whole source. Each observation is
original analysis, not an adaptation of the source file.

#### deanpeters/Product-Manager-Skills

| Entry and source                      | Relevance | Useful mechanism and evidence                                                                       | Limitation and response                                                                                                  |
| ------------------------------------- | --------- | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| 1. [user-story][s01]                  | Direct    | Common Pitfalls contrasts stated actions with a meaningful reason for doing them.                   | Retain outcome-first framing without requiring a fixed story sentence or Gherkin format.                                 |
| 2. [user-story-splitting][s02]        | Direct    | Named splitting patterns provide concrete alternatives when a drafter is stuck.                     | Add an optional prompt menu, not a mandatory sequence or a rule that many acceptance scenarios always require splitting. |
| 3. [user-story-mapping][s03]          | Adjacent  | Backbone, steps and tasks reveal workflow gaps.                                                     | Keep detailed journey mapping separate; do not import suggested activity counts into item refinement.                    |
| 4. [user-story-mapping-workshop][s04] | Adjacent  | Facilitation Source of Truth delegates interaction conventions rather than duplicating them.        | Retain companion-skill boundaries; omit mandatory workshop interaction and fixed release-tier proportions.               |
| 5. [epic-breakdown-advisor][s05]      | Direct    | Pre-Split Validation checks value before decomposition; split evaluation considers low-value scope. | Add an explicit missing-value checkpoint. Omit universal day ranges and unsupported effort fields.                       |
| 6. [epic-hypothesis][s06]             | Adjacent  | Hypothesis and discovery work distinguish expected benefit from demonstrated outcome.               | Add a proportionate feedback question; do not require every maintenance or mandated item to become a product experiment. |
| 7. [prd-development][s07]             | Adjacent  | Labels distinguish assumptions from open questions in a structured specification.                   | Add lightweight evidence-status labels; omit its full multi-phase PRD workflow.                                          |
| 8. [problem-statement][s08]           | Adjacent  | Solution Smuggling highlights when a purported need already dictates implementation.                | Retain separation of problem and solution without requiring an emotional persona template for an API.                    |
| 9. [jobs-to-be-done][s09]             | Adjacent  | Repeatedly examining the reason for a request can separate motivation from the requested mechanism. | Keep detailed discovery outside scope; do not invent motives while refining supplied requirements.                       |
| 10. [prioritization-advisor][s10]     | Adjacent  | Its anti-dogmatic framing recognises that framework choice depends on context.                      | Retain team-specific judgement; examples of scoring are not real inputs or authority to rank the user's backlog.         |

#### phuryn/pm-skills

| Entry and source                         | Relevance | Useful mechanism and evidence                                                                                 | Limitation and response                                                                                                                            |
| ---------------------------------------- | --------- | ------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| 11. [user-stories][s11]                  | Direct    | Card, conversation and confirmation distinguish short item wording from shared understanding and acceptance.  | Retain the distinction between presentation and delivery detail; do not guarantee independence or Sprint fit from prose.                           |
| 12. [job-stories][s12]                   | Direct    | Situation-first wording offers an alternative when a trigger is more informative than a role.                 | Retain optional story grammar rather than requiring either a role-first or situation-first formula.                                                |
| 13. [wwas][s13]                          | Direct    | Why, what and acceptance separate benefit, scope and verification.                                            | Retain those concerns; concise acceptance must not erase mandatory detail or imply guaranteed independence.                                        |
| 14. [test-scenarios][s14]                | Adjacent  | Starting conditions, role, steps and expected outcomes make examples executable.                              | Add concrete state, action and result guidance, without expanding refinement into a complete QA plan.                                              |
| 15. [sprint-plan][s15]                   | Adjacent  | Planning instructions connect dependencies with supplied velocity and capacity information.                   | Retain real prerequisite disclosure. Capacity planning is separate; calculate only from supplied team evidence, never infer it from wording.       |
| 16. [analyze-feature-requests][s16]      | Adjacent  | Request analysis seeks the underlying problem rather than treating a suggested feature as the need.           | Add a missing-value checkpoint. Do not infer importance or satisfaction scores from a request alone or automatically reject a customer's solution. |
| 17. [identify-assumptions-existing][s17] | Adjacent  | Value, usability, viability and feasibility perspectives surface different uncertainties.                     | Add explicit statement status and resolution evidence, not unsupported confidence ratings or a mandatory discovery taxonomy.                       |
| 18. [prioritize-assumptions][s18]        | Adjacent  | Risk and impact analysis distinguish further investigation from proceeding or rejecting a proposal.           | Separate proposed exclusion from approved scope reduction; omit numerical risk calculations without inputs.                                        |
| 19. [create-prd][s19]                    | Adjacent  | Completion is framed around decision-blocking gaps, with targeted clarification rather than document padding. | Retain questions that materially affect the split; omit an arbitrary question quota or compulsory PRD production.                                  |
| 20. [pre-mortem][s20]                    | Adjacent  | Risk action plans connect potential failure with mitigation, accountable function and decision timing.        | Add decision impact and agreed roles/dates. Omit fixed launch horizons, automatic post-launch deferral and guessed owners or deadlines.            |

#### product-on-purpose/pm-skills

| Entry and source                           | Relevance | Useful mechanism and evidence                                                                                           | Limitation and response                                                                                                                      |
| ------------------------------------------ | --------- | ----------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 21. [deliver-user-stories][s21]            | Direct    | When NOT to Use and the quality checklist separate story authoring from neighbouring outputs and implementation detail. | Retain scope boundaries and subordinate tasks; do not turn independence into an unsupported binary guarantee.                                |
| 22. [deliver-acceptance-criteria][s22]     | Direct    | Workflow and checklist explicitly examine success, edge cases, error states and quality constraints.                    | Add applicable scenario categories and concrete results, not compulsory bucket counts. Preserve rule-level source traceability.              |
| 23. [deliver-edge-cases][s23]              | Adjacent  | Boundary walkthroughs expose off-by-one errors and empty or failure states.                                             | Add a sourced boundary example; a feature-wide catalogue is beyond the default story proposal.                                               |
| 24. [deliver-prd][s24]                     | Adjacent  | Conditional AI-behaviour evidence and escalation guidance distinguish verification from unsupported claims.             | Retain explicit evidence limits and decision responsibility; do not import an AI-specific execution contract into every story.               |
| 25. [iterate-refinement-notes][s25]        | Direct    | Open questions need accountable owners and review timing rather than disappearing after discussion.                     | Add decision effect, known role and agreed date; session notes are not authority to invent decisions or estimates.                           |
| 26. [develop-spike-summary][s26]           | Adjacent  | A completed investigation should answer its original question and state the decision it supports.                       | Retain bounded research and evidence. A proposed spike is not a completed finding; allow inconclusive results rather than forcing certainty. |
| 27. [define-hypothesis][s27]               | Adjacent  | Separates an expected outcome from an assumption that the solution already works.                                       | Add a feedback prompt where useful; numeric success targets require agreed evidence, not automatic completion of a template.                 |
| 28. [define-prioritization-framework][s28] | Adjacent  | Missing-input protocols and evidence distinctions prevent unsupported scoring.                                          | Retain explicit unknowns and add resolution evidence; do not import formal prioritisation machinery into the default refinement output.      |
| 29. [develop-solution-brief][s29]          | Adjacent  | Explicit non-goals and considered alternatives make the boundary understandable.                                        | Retain exclusions and split rationale; do not require a stakeholder pitch or fixed document length.                                          |
| 30. [foundation-build-risk-review][s30]    | Adjacent  | Evidence strength and fallback instructions keep missing evidence or unavailable companion skills visible.              | Add a safe fallback from supplied material. Do not import a pre-build investment gate or fabricate missing discovery evidence.               |
| 31. [define-problem-statement][s31]        | Adjacent  | The quality checklist separates the problem from a prescribed implementation.                                           | Retain outcome/task separation; a full problem-framing exercise is not always needed for an established requirement.                         |
| 32. [discover-journey-map][s32]            | Adjacent  | Research absence is explicitly labelled instead of presented as observed user behaviour.                                | Add evidence-status labels without invented confidence. Keep detailed research synthesis and emotional journeys separate.                    |

#### borghei/Claude-Skills

| Entry and source                 | Relevance | Useful mechanism and evidence                                                                               | Limitation and response                                                                                                                 |
| -------------------------------- | --------- | ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| 33. [backlog-refinement][s33]    | Direct    | Scope and integration boundaries distinguish refinement from adjacent planning work.                        | Retain narrow scope and evidence-based INVEST. A described numerical scorer or promotion threshold cannot certify contextual readiness. |
| 34. [story-splitting][s34]       | Direct    | Quick Start checks user value before choosing a split and relates the boundary to the next useful delivery. | Add an explicit value checkpoint and optional split prompts; do not treat a catalogue as canonical or mandatory.                        |
| 35. [story-mapping][s35]         | Adjacent  | Its limitations recognise that a map supports shared understanding rather than guaranteeing accuracy.       | Retain draft status and source checks; do not expand a story proposal into a mandatory journey/release map.                             |
| 36. [dependency-map][s36]        | Adjacent  | Dependency caveats stress that maps become stale as plans change.                                           | Retain current prerequisites and decision effects; program-level critical-path tooling is outside the core skill.                       |
| 37. [test-scenarios][s37]        | Adjacent  | Scenario categories include empty, concurrent, accessibility and security cases.                            | Add applicable categories without fixed scenario quotas or a full QA-plan requirement.                                                  |
| 38. [agile-product-owner][s38]   | Direct    | Splitting decision logic and research fallback provide concrete options when a story remains broad.         | Add an optional menu. Omit fixed point ceilings, prescribed prioritisation weights and standard capacity percentages.                   |
| 39. [scrum-master][s39]          | Adjacent  | Caveats qualify team-health measures as contextual heuristics.                                              | Retain contextual judgement; forecasting, coaching and team analytics are not item refinement.                                          |
| 40. [feature-flag-strategy][s40] | Adjacent  | Flag categories and lifecycle distinctions expose rollout and removal obligations.                          | Add proportionate delivery-safety prompts; a flag does not establish that partial behaviour is safe or Done.                            |

#### aj-geddes/useful-ai-prompts

| Entry and source                     | Relevance | Useful mechanism and evidence                                                                                                | Limitation and response                                                                                                                                                     |
| ------------------------------------ | --------- | ---------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 41. [user-story-writing][s41]        | Direct    | Quick Start and practice lists connect acceptance, stakeholder review and unnecessary dependency avoidance.                  | Retain team review. Much guidance is delegated to unread references; the main file alone cannot establish the depth of its splitting method.                                |
| 42. [requirements-gathering][s42]    | Adjacent  | Practice lists discourage relying on memory or verbal agreements instead of recorded requirements.                           | Retain complete-source retrieval and evidence limits; do not assess its linked traceability or elicitation guides without reading them.                                     |
| 43. [dependency-tracking][s43]       | Adjacent  | Practice lists distinguish dependency priorities and encourage removing unnecessary coupling.                                | Retain actual prerequisite disclosure; detailed program dashboards and critical-path analysis are separate outputs.                                                         |
| 44. [technical-debt-assessment][s44] | Adjacent  | The assessment framing treats technical improvements as evidence-based work rather than artificial user personas.            | Retain distinct technical items with observable results; linked assessment guides are not evaluated and debt scoring is outside core scope.                                 |
| 45. [project-estimation][s45]        | Adjacent  | Quick Start demonstrates a three-point estimation calculation that requires supplied estimates.                              | Do not import an estimation workflow into refinement. The method is not intrinsically fabrication, but numbers cannot be inferred from ticket prose or imposed on the team. |
| 46. [agile-sprint-planning][s46]     | Adjacent  | Practice lists reject using story points as employee performance measures or treating a vote as a substitute for discussion. | Retain team judgement; capacity and ceremony planning require separate inputs and are not compulsory refinement outputs.                                                    |

#### a53ali/ai-dev

| Entry and source                         | Relevance | Useful mechanism and evidence                                                                                                                                | Limitation and response                                                                                                                                                               |
| ---------------------------------------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 47. [backlog-refinement][s47]            | Direct    | User Story Template and refinement instructions distinguish context, exclusions and dependencies; estimate disagreement can reveal assumptions.              | Retain explicit scope and unknowns. Omit automatic INVEST readiness, fixed points and cadences, invented estimates and unauthorised tracker writes.                                   |
| 48. [story-slicing][s48]                 | Direct    | Codebase Analysis and Story Output Template connect candidate slices to contract, schema and cross-cutting impact.                                           | Retain targeted code grounding. Omit mandatory all-layer changes, inferred sprint durations, unconditional quality deferral, fixed spike caps and automatic issue creation.           |
| 49. [acceptance-criteria][s49]           | Direct    | AC Writing Checklist and Scenario Coverage Template make initial state, action and observable success, rejection, permission and state transitions explicit. | Add an explicit acceptance-writing procedure. Omit scenario-count splitting thresholds, invented example limits and a universal Definition of Ready.                                  |
| 50. [technical-debt-prioritization][s50] | Adjacent  | Identify the Debt and Frame for Stakeholders connect technical work to observable engineering or business consequences.                                      | Retain distinct technical items and evidence of value. Omit default capacity allocation, additive priority scores and unsupported claims about incident or productivity improvements. |

### Story-to-task guidance and example provenance

The two-level procedure, acceptance-to-task links and complete decomposition example in
`skills/refining-backlog-items/references/examples.md` are original authored material, not
imported or adapted templates. The fictional baseline, requirements, labels and developer plan
illustrate reasoning rather than a real product or team.

Conceptual attribution:

- Bill Wake supplies the distinction between INVEST stories and specific, measurable tasks; the
  Scrum Guide places sizing and implementation planning with developers.
- Humanizing Work informs comparison of useful story boundaries; GOV.UK informs needs and
  outcome-based acceptance. None supplies the fictional requirements or task plan.
- Story, splitting and acceptance skills from the public repositories below inform the assessment of
  story value, splitting, acceptance and technical impact.
- Bidirectional task coverage, explicit shared-work placement and the complete example are original
  synthesis. Similar terminology in a journey map does not establish that it describes developer
  implementation tasks.

The skill uses no scoring script: identifying an outcome and assessing INVEST require contextual
judgement and team evidence.

### Public-skill attribution and terms

Checked on 2026-10-19 against the root `LICENSE` at each pinned revision. No more specific licence
file was found in the selected files' ancestor directories; this is not a legal clearance of every
linked reference or repository asset. The selected main files have no conflicting file-level terms:
`product-on-purpose` declares Apache-2.0 and `borghei` declares MIT plus Commons Clause; the others
do not state a different file-level licence. No third-party instructional text, code, diagrams or
templates are bundled in the skill.

| Source repository                      | Attribution from source                                                                         | Verified root terms                                                   | Reuse boundary                                                                                                                                         |
| -------------------------------------- | ----------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| deanpeters/Product-Manager-Skills      | Public repository owner: `deanpeters`; root licence text has no work-specific copyright notice. | [CC-BY-NC-SA-4.0][dean-license]                                       | Reference and original analysis only. Do not import material into this MIT bundle without resolving non-commercial and share-alike conditions.         |
| phuryn/pm-skills                       | Copyright (c) 2026 Pawel Huryn.                                                                 | [MIT][phuryn-license]                                                 | Research only. A later copy or substantial portion must retain the copyright and permission notice.                                                    |
| product-on-purpose/pm-skills           | Copyright 2026 Jonathan Prisant.                                                                | [Apache-2.0][purpose-license]                                         | Research only. A later import needs the full licence, retained applicable notices and notices identifying modified files; check any applicable NOTICE. |
| borghei/Claude-Skills                  | Copyright (c) 2025-2026 Amin Borghei; licensor identified as Amin Borghei (borghei).            | [MIT plus Commons Clause v1.0][borghei-license], not unqualified MIT. | Research only. Do not omit the restriction on selling the software or its required attribution and condition notice.                                   |
| aj-geddes/useful-ai-prompts            | Copyright (c) 2025 AJ Geddes.                                                                   | [MIT][geddes-license]                                                 | Research only. A later copy or substantial portion must retain the copyright and permission notice.                                                    |
| a53ali/ai-dev                          | Copyright (c) 2026 Adil Ali.                                                                    | [MIT][a53ali-license]                                                 | Research only. A later copy or substantial portion must retain the copyright and permission notice.                                                    |
| Ethanwithtech/AI-Product-Manager-Agent | Repository owner: `Ethanwithtech`.                                                              | [CC-BY-NC-SA-4.0][splitting-license]                                  | Research only. Do not import into this MIT bundle without resolving non-commercial and share-alike restrictions.                                       |

## Dead ends

- **Fixed ceilings, quotas and automatic scores.** Several comparators prescribe fixed story-point
  ceilings, scenario-count splitting thresholds, universal meeting cadences, automatic INVEST
  readiness scores or default tracker mutations. These were rejected: estimation and prioritisation
  require appropriate inputs, team ownership and a separate request, and a worked example's numbers
  are not evidence about the current team's work.
- **Treating file count as independent consensus.** The 50 files came from six repositories that
  share wording and frameworks, so repeated prescriptions across files do not count as independent
  validation.
- **Equating journey-map "tasks" with developer tasks.** Journey activities describe what a user
  does, whereas developer tasks describe how the team proposes to deliver accepted behaviour.

## Open questions

- **Measured skill behaviour.** The skill's example prompts and failure patterns are manual review
  aids, not executed behavioural tests. Triggering accuracy, requirement retention and output
  quality still require separately scoped comparative runs before any claim of measured improvement.
- **Unread upstream companions.** Only the 50 main `SKILL.md` files were evaluated; their linked
  templates, scripts, references and author test claims were not read or executed.

[s01]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/user-story/SKILL.md
[s02]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/user-story-splitting/SKILL.md
[s03]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/user-story-mapping/SKILL.md
[s04]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/user-story-mapping-workshop/SKILL.md
[s05]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/epic-breakdown-advisor/SKILL.md
[s06]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/epic-hypothesis/SKILL.md
[s07]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/prd-development/SKILL.md
[s08]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/problem-statement/SKILL.md
[s09]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/jobs-to-be-done/SKILL.md
[s10]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/skills/prioritization-advisor/SKILL.md
[s11]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-execution/skills/user-stories/SKILL.md
[s12]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-execution/skills/job-stories/SKILL.md
[s13]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-execution/skills/wwas/SKILL.md
[s14]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-execution/skills/test-scenarios/SKILL.md
[s15]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-execution/skills/sprint-plan/SKILL.md
[s16]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-product-discovery/skills/analyze-feature-requests/SKILL.md
[s17]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-product-discovery/skills/identify-assumptions-existing/SKILL.md
[s18]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-product-discovery/skills/prioritize-assumptions/SKILL.md
[s19]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-execution/skills/create-prd/SKILL.md
[s20]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/pm-execution/skills/pre-mortem/SKILL.md
[s21]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/deliver-user-stories/SKILL.md
[s22]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/deliver-acceptance-criteria/SKILL.md
[s23]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/deliver-edge-cases/SKILL.md
[s24]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/deliver-prd/SKILL.md
[s25]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/iterate-refinement-notes/SKILL.md
[s26]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/develop-spike-summary/SKILL.md
[s27]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/define-hypothesis/SKILL.md
[s28]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/define-prioritization-framework/SKILL.md
[s29]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/develop-solution-brief/SKILL.md
[s30]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/foundation-build-risk-review/SKILL.md
[s31]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/define-problem-statement/SKILL.md
[s32]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/skills/discover-journey-map/SKILL.md
[s33]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/project-management/execution/backlog-refinement/SKILL.md
[s34]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/project-management/execution/story-splitting/SKILL.md
[s35]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/project-management/execution/story-mapping/SKILL.md
[s36]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/project-management/execution/dependency-map/SKILL.md
[s37]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/project-management/execution/test-scenarios/SKILL.md
[s38]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/product-team/agile-product-owner/SKILL.md
[s39]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/project-management/scrum-master/SKILL.md
[s40]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/project-management/execution/feature-flag-strategy/SKILL.md
[s41]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/skills/user-story-writing/SKILL.md
[s42]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/skills/requirements-gathering/SKILL.md
[s43]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/skills/dependency-tracking/SKILL.md
[s44]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/skills/technical-debt-assessment/SKILL.md
[s45]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/skills/project-estimation/SKILL.md
[s46]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/skills/agile-sprint-planning/SKILL.md
[s47]:
  https://github.com/a53ali/ai-dev/blob/2796e903c7b0c951548a754b53325e69503abe0d/skills/manager/backlog-refinement/SKILL.md
[s48]:
  https://github.com/a53ali/ai-dev/blob/2796e903c7b0c951548a754b53325e69503abe0d/skills/manager/story-slicing/SKILL.md
[s49]:
  https://github.com/a53ali/ai-dev/blob/2796e903c7b0c951548a754b53325e69503abe0d/skills/qa/acceptance-criteria/SKILL.md
[s50]:
  https://github.com/a53ali/ai-dev/blob/2796e903c7b0c951548a754b53325e69503abe0d/skills/manager/technical-debt-prioritization/SKILL.md
[skillsmp]: https://skillsmp.com/creators/a53ali/ai-dev/skills-manager-backlog-refinement
[lobehub]: https://lobehub.com/skills/borghei-claude-skills-backlog-refinement
[splitting]:
  https://github.com/Ethanwithtech/AI-Product-Manager-Agent/blob/f019a3e9075db5cec0a694e068077e1a12aa9a2d/skills/user-story-splitting/SKILL.md
[dean-license]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/LICENSE
[phuryn-license]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/LICENSE
[purpose-license]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/LICENSE
[geddes-license]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/LICENSE
[a53ali-license]:
  https://github.com/a53ali/ai-dev/blob/2796e903c7b0c951548a754b53325e69503abe0d/LICENSE
[borghei-license]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/LICENSE
[splitting-license]:
  https://github.com/Ethanwithtech/AI-Product-Manager-Agent/blob/f019a3e9075db5cec0a694e068077e1a12aa9a2d/LICENSE
