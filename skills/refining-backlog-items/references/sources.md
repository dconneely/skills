---
ownership: authored
license: MIT
copyright: 2026 refining-backlog-items contributors
provenance: Original source assessment; no third-party files bundled.
---

# Sources and comparable skills

This skill is original prose informed by the sources below, not a copy or adaptation of their files.
Public skill listings are discovery aids, not authorities on Agile practice. Follow their links to
the source and check claims against primary guidance; do not install or execute them merely to
research a proposal.

## Primary guidance

- [Bill Wake: INVEST in Good Stories, and SMART Tasks][wake]. The original INVEST explanation treats
  stories as negotiable conversations and tasks as specific, measurable contributions to a story.
  Independence is desirable but not always fully achievable; estimation depends on team
  understanding. Task time limits need team agreement, not invented estimates.
- [The Scrum Guide, November 2020](https://scrumguides.org/scrum-guide.html). See Product Backlog,
  Sprint Planning and Definition of Done. Refinement makes items smaller and more precise;
  developers size and plan their work. INVEST, story syntax and story points are not prescribed. A
  separate Definition of Ready is a team practice, not a required Scrum artefact.
- [GOV.UK Service Manual: writing user stories][govuk]. Ground stories in actor, need and goal, with
  outcome-based acceptance criteria. The full sentence template is optional. Its human-service
  context needs interpretation for an API product, not an invented UI or persona.
- [Humanizing Work: guide to splitting user stories][humanizing-work]. Explains vertical slices and
  patterns including operations, business-rule and data variations, simple cases and research. CRUD
  splitting can be legitimate; workflow steps do not necessarily deliver value alone. Evaluate
  alternatives rather than following a mechanical recipe.

These sources differ in audience and how strongly they prescribe practices. Numerical sizing
suggestions are heuristics, not universal constraints. A useful slice need not independently justify
release. Do not apply suggestions to defer security, validation or other non-functional behaviour
when doing so would violate mandatory safeguards, agreed acceptance criteria or the Definition of
Done.

## Comparable public skills

The [50-skill comparison](skill-comparison.md) records the selection method, rubric, individual
findings and pinned source files; read it only when changing this skill, not to refine an item. It
compares relevant instructions, not catalogue rankings or measured model performance. Attribution is
to the public repositories and copyright holders below; citations do not imply their endorsement.

Discovery includes GitHub repository search, the [SkillsMP backlog-refinement listing][skillsmp] and
the [LobeHub backlog-refinement listing][lobehub]. Catalogue descriptions are not evidence of the
upstream licence or the correctness of a practice. The exact upstream instructions are the
comparison evidence.

[Ethanwithtech/AI-Product-Manager-Agent: user-story-splitting][splitting] is an additional
reference, not one of the 50 comparison entries. It offers split examples and coverage reasoning,
but multiple acceptance scenarios, shared benefits or dependencies do not alone prove a bad story.
Related repositories may contain similar approaches; file count is not evidence of independent
consensus.

The skill uses no scoring script: identifying an outcome and assessing INVEST require contextual
judgement and team evidence. Deterministic checks could verify a supplied coverage structure, but
cannot certify the quality of a story from its wording.

### Story-to-task guidance and example provenance

The two-level procedure, acceptance-to-task links and
[complete decomposition example](examples.md#complete-decomposition-example) are original authored
material, not imported or adapted templates. The fictional baseline, requirements, labels and
developer plan exist to illustrate reasoning; they are not claims about a real product or team.

The conceptual attribution is:

- Bill Wake supplies the distinction between INVEST stories and specific, measurable tasks; the
  Scrum Guide places sizing and implementation planning with developers.
- Humanizing Work informs comparison of useful story boundaries; GOV.UK informs needs and
  outcome-based acceptance. None supplies the fictional requirements or task plan.
- Comparison entries 1, 5, 11, 21, 22, 34, 38, 48 and 49 inform the assessment of story value,
  splitting, acceptance and technical impact. Their pinned files, repository attribution and licence
  boundaries remain in the comparison and register below.
- Bidirectional task coverage, explicit shared-work placement and the complete example are this
  skill's original synthesis. Similar terminology in a journey map does not establish that it
  describes developer implementation tasks.

These citations credit the sources without implying endorsement or claiming that their text is
MIT-licensed. No third-party instructional wording, task template, diagram or code is incorporated;
no additional permission or redistribution grant is claimed. The bundle's MIT terms cover the
original guidance and fictional example, not the cited works or user-supplied requirements.

## Permissions and provenance

The checklist, fill-in template, worked examples and skill instructions are original MIT-licensed
material, with the full grant in [LICENCE](../LICENCE). They use general ideas from the cited
guidance, not copied text, diagrams, flowcharts, scoring code or templates. Their licence does not
relicense external works or material a user inserts into the template.

The following records distinguish verified terms from unverified permission. No separate
redistribution permission has been requested. Recheck the exact file and revision before importing
any third-party material.

| External source                        | Terms checked                                                               | Reuse boundary                                                                                                                           |
| -------------------------------------- | --------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Wake's article                         | No redistribution grant verified.                                           | Link and original discussion of the ideas only; no article text bundled.                                                                 |
| Scrum Guide 2020                       | CC-BY-SA-4.0, declared in the guide.                                        | Link and original commentary only. A copied or adapted guide would need its attribution, licence and applicable share-alike conditions.  |
| GOV.UK user-story guide                | File-specific reuse terms not verified.                                     | Link and original discussion only; verify applicable terms and exceptions before copying.                                                |
| Humanizing Work splitting guide        | No redistribution grant verified for article text or downloadable diagrams. | Link and original discussion only; no flowchart or downloadable asset bundled.                                                           |
| Public skills in the comparison        | Exact revisions, root licence texts and attribution are recorded below.     | Research and original commentary only; no skill instructions, scripts, diagrams or templates imported.                                   |
| Ethanwithtech/AI-Product-Manager-Agent | [CC-BY-NC-SA-4.0 at the reviewed revision][splitting-license].              | Research only. Do not import its skill into this MIT bundle; non-commercial and share-alike restrictions require separate consideration. |
| SkillsMP and LobeHub listings          | No redistribution grant verified for catalogue content.                     | Discovery and comparison links only; upstream licence statements require upstream verification.                                          |

### Public-skill attribution and terms

Checked on 2026-10-19 against the root `LICENSE` at each pinned revision. The comparison links each
file to that same revision. No more specific licence file was found in the selected files' ancestor
directories; this is not a legal clearance of every linked reference or repository asset. The
attribution column distinguishes an explicit copyright notice from repository ownership.

The selected main files have no conflicting file-level terms: `product-on-purpose` declares
Apache-2.0 and `borghei` declares MIT plus Commons Clause; the others do not state a different
file-level licence. Their linked references and assets can still require separate checks.

| Comparison entries | Source repository                 | Attribution from source                                                                         | Verified root terms                                                   | Reuse boundary                                                                                                                                         |
| ------------------ | --------------------------------- | ----------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1-10               | deanpeters/Product-Manager-Skills | Public repository owner: `deanpeters`; root licence text has no work-specific copyright notice. | [CC-BY-NC-SA-4.0][dean-license]                                       | Reference and original analysis only. Do not import material into this MIT bundle without resolving non-commercial and share-alike conditions.         |
| 11-20              | phuryn/pm-skills                  | Copyright (c) 2026 Pawel Huryn.                                                                 | [MIT][phuryn-license]                                                 | Research only. A later copy or substantial portion must retain the copyright and permission notice.                                                    |
| 21-32              | product-on-purpose/pm-skills      | Copyright 2026 Jonathan Prisant.                                                                | [Apache-2.0][purpose-license]                                         | Research only. A later import needs the full licence, retained applicable notices and notices identifying modified files; check any applicable NOTICE. |
| 33-40              | borghei/Claude-Skills             | Copyright (c) 2025-2026 Amin Borghei; licensor identified as Amin Borghei (borghei).            | [MIT plus Commons Clause v1.0][borghei-license], not unqualified MIT. | Research only. Do not omit the restriction on selling the software or its required attribution and condition notice.                                   |
| 41-46              | aj-geddes/useful-ai-prompts       | Copyright (c) 2025 AJ Geddes.                                                                   | [MIT][geddes-license]                                                 | Research only. A later copy or substantial portion must retain the copyright and permission notice.                                                    |
| 47-50              | a53ali/ai-dev                     | Copyright (c) 2026 Adil Ali.                                                                    | [MIT][a53ali-license]                                                 | Research only. A later copy or substantial portion must retain the copyright and permission notice.                                                    |

This register records source credit and permission boundaries, not ownership of the cited authors'
ideas. The original comparison and bundled guidance do not reproduce third-party instructional text,
code, diagrams or templates. A source citation alone would not satisfy the terms for importing such
material. No separate permissions or endorsements have been obtained.

For any future copied or adapted asset, record its exact source URL pinned to a revision or release
where available, source copyright notice, licence identifier and full terms, any separate permission
evidence, and a modification notice. Keep these with the file, not just this register. Do not mark a
renamed, reformatted or translated source as original material.

[wake]: https://xp123.com/invest-in-good-stories-and-smart-tasks/
[govuk]: https://www.gov.uk/service-manual/agile-delivery/writing-user-stories
[humanizing-work]:
  https://www.humanizingwork.com/the-humanizing-work-guide-to-splitting-user-stories/
[skillsmp]: https://skillsmp.com/creators/a53ali/ai-dev/skills-manager-backlog-refinement
[lobehub]: https://lobehub.com/skills/borghei-claude-skills-backlog-refinement
[dean-license]:
  https://github.com/deanpeters/Product-Manager-Skills/blob/cfcb697f14b8891d8b3ec43c16c3547df3e70e13/LICENSE
[phuryn-license]:
  https://github.com/phuryn/pm-skills/blob/07b34f64ee828df08953f505b7f747aef85ae7c6/LICENSE
[purpose-license]:
  https://github.com/product-on-purpose/pm-skills/blob/4100cb88ba0521c2b562a950823351e9cd20e5a7/LICENSE
[geddes-license]:
  https://github.com/aj-geddes/useful-ai-prompts/blob/3f5182cfd739fc113f4af5244a1cf342ad7f7911/LICENSE
[splitting]:
  https://github.com/Ethanwithtech/AI-Product-Manager-Agent/blob/f019a3e9075db5cec0a694e068077e1a12aa9a2d/skills/user-story-splitting/SKILL.md
[a53ali-license]:
  https://github.com/a53ali/ai-dev/blob/2796e903c7b0c951548a754b53325e69503abe0d/LICENSE
[borghei-license]:
  https://github.com/borghei/Claude-Skills/blob/4a698e8d07856fdca9ec3e69082a9d68c8dd45d0/LICENSE
[splitting-license]:
  https://github.com/Ethanwithtech/AI-Product-Manager-Agent/blob/f019a3e9075db5cec0a694e068077e1a12aa9a2d/LICENSE
