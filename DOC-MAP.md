# Documentation map

What each document in this project is for, who reads it, how long it lives, and **where a given fact
belongs**. Start here when you have something to write down and are not sure which file it goes in.

## Where does it go?

The kind of sentence you are writing usually settles it:

| If you are writing...                                  | It belongs in                                                     |
| ------------------------------------------------------ | ----------------------------------------------------------------- |
| "the system does X"                                    | the specification                                                 |
| "X is out of scope"                                    | the specification's scope                                         |
| "we chose X because Y"                                 | an ADR                                                            |
| "X used to be Y, now it is Z"                          | the changelog                                                     |
| "we should do X", or "X is worth doing once Y is true" | the plan, naming any trigger Y                                    |
| "X is deliberately not tested"                         | `docs/testing.md`                                                 |
| "source A says X, and I checked"                       | a research note                                                   |
| "this code is like this because..."                    | a comment beside it, or an ADR it names if the reason spans files |
| "this code used to..."                                 | the commit message, never a comment                               |
| "this code should also..."                             | the plan; a `TODO` names the entry                                |
| "run step 1, then step 2"                              | a how-to guide (`docs/howto/`)                                    |
| "an agent working here needs to know X"                | `AGENTS.md` if routing or a hazard, else the fact's own document  |
| "when asked for X, an agent should Y"                  | a skill under `skills/` - product                                 |
| "this is how each document is used"                    | this file                                                         |

## Layout

```text
DOC-MAP.md               this file - the map
README.md                orientation, one screen, links outward
AGENTS.md                orientation for coding agents - routes here
CHANGELOG.md             what shipped
docs/
  spec.md                the behaviour contract - an index once it grows
  plan/README.md         single ranked backlog, entries tagged bug/debt/feature/docs
  plan/*.md              per-entry plan notes
  decisions/*.md         decisions, numbered, accepted only by the owner
  research/*.md          sourced findings with confidence levels
  testing.md             test strategy, and what is deliberately not covered
  howto/*.md             step-by-step procedures that recur
skills/                  product: the skills, one directory each
test/evals/              evaluation fixtures and answer keys, one directory per skill
```

For `skills/review-pr-with-agents/`, `SKILL.md` owns the portable review procedure, `templates/`
owns the reviewer and consolidation report contracts, and `references/` owns the single-agent
procedure, shared checklist and Copilot CLI review adapter. Native Copilot execution facts belong in
`skills/running-agent-clis/references/copilot-cli.md`, not the review adapter.
`skills/evaluate-agent-instructions/` owns the explicit evaluation procedure and its references;
each explicit-only skill's `agents/openai.yaml` owns its Codex invocation policy.

A directory's index, if it has one, is its `README.md`. A `docs/name.md` that outgrows one file
moves to `docs/name/README.md`, with its parts beside it and every link to it fixed in the same
commit; `docs/name.md` never sits beside `docs/name/`. The specification is the usual case: its
members can be machine-readable - schemas, interface definitions - and each gets its own row below.

## Artefacts

| Artefact              | Purpose                                                                                                                  | Content     | Mutability         | Audience                     |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------ | ----------- | ------------------ | ---------------------------- |
| `DOC-MAP.md`          | This map: what each document is for, and where a fact belongs                                                            | routing     | rewritten in place | contributor                  |
| `README.md`           | Orients a newcomer in one screen, and links outward                                                                      | orientation | rewritten in place | owner, contributor, consumer |
| `AGENTS.md`           | **Loaded every session**. Routes a coding agent to this map, and names the hazards specific to working here              | routing     | rewritten in place | contributor (agents)         |
| `docs/spec.md`        | The behaviour contract. Uses [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) keywords for requirement strength        | behaviour   | rewritten in place | consumer, contributor        |
| `docs/decisions/*.md` | Why a choice was made. Follows the [MADR](https://adr.github.io/madr/) minimal template; rules in `0000-template.md`     | rationale   | amendable          | owner, contributor           |
| `CHANGELOG.md`        | What shipped that users can see. Follows [Keep a Changelog](https://keepachangelog.com) and [SemVer](https://semver.org) | history     | append-only        | consumer                     |
| `docs/plan/README.md` | Single ranked backlog, entries tagged bug/debt/feature/docs                                                              | intent      | volatile           | owner, contributor           |
| `docs/research/*.md`  | Sourced findings with explicit confidence levels, named `NNNN-title.md`; shape in `0000-template.md`                     | finding     | rewritten in place | contributor                  |
| `docs/testing.md`     | Test strategy, and what is deliberately _not_ covered                                                                    | coverage    | rewritten in place | contributor                  |
| `docs/plan/*.md`      | Plan notes for one entry                                                                                                 | intent      | disposable         | contributor                  |
| `docs/howto/*.md`     | Step-by-step procedures that recur. How-to in [Diátaxis](https://diataxis.fr) terms                                      | procedure   | rewritten in place | contributor, operator        |
| `skills/`             | **Product.** The skills, one directory each, that agents load                                                            | procedure   | rewritten in place | end-user                     |
| `test/evals/`         | Synthetic, deliberately flawed projects for evaluating each skill, with their answer keys; never installed or deployed   | source      | rewritten in place | contributor                  |

## Property values

The closed sets used in the artefacts table:

| Property   | Values                                                                                                                                                                               |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Content    | `routing`, `orientation`, `behaviour`, `deviation`, `rationale`, `intent`, `history`, `finding`, `vocabulary`, `procedure`, `coverage`, `index`, `source`, `template`, `instruction` |
| Mutability | `rewritten in place`, `amendable`, `append-only`, `volatile`, `disposable`, `generated`                                                                                              |
| Audience   | one or more of `owner`, `contributor`, `consumer`, `end-user`, `operator`                                                                                                            |

## Lifecycle

| Artefact                    | Created when                           | Removed / closed when                                            |
| --------------------------- | -------------------------------------- | ---------------------------------------------------------------- |
| `DOC-MAP.md`                | the structure is first agreed          | never - revised when an artefact is added, removed or repurposed |
| `README.md`                 | project starts                         | never                                                            |
| `AGENTS.md`                 | agents began working in the repository | never                                                            |
| `docs/spec.md`              | behaviour is decided                   | never - edited forever                                           |
| `docs/decisions/*.md`       | a choice a newcomer would question     | deprecated or deleted, with the owner's permission               |
| `CHANGELOG.md` entry        | with each user-visible change          | never                                                            |
| `docs/plan/README.md` entry | idea occurs - one paragraph, no design | **deleted** when done, not struck through                        |
| `docs/research/*.md`        | a question is investigated             | never - confidence gets revised                                  |
| `docs/testing.md`           | the second test approach appears       | never                                                            |
| `docs/plan/*.md`            | work begins on an entry                | work completes                                                   |
| `docs/howto/*.md`           | a procedure recurs                     | when automated away or obsolete                                  |
| `skills/`                   | the first skill is written here        | when no skill is maintained here                                 |
| `test/evals/`               | a skill's output is first evaluated    | when the skill is removed                                        |

## Flow

A change moves through the documents in this order:

`docs/plan/README.md` entry -> (optional `docs/plan/` note) -> **ADR** if a real choice was made ->
regenerate **`docs/decisions/README.md`** if kept -> **`docs/spec.md`** updated in present tense ->
**`CHANGELOG.md`** line if user-visible -> `docs/plan/README.md` entry **deleted**.

Most changes skip the ADR and the plan note. Nothing skips the deletion.

## Rules

1. **Facts have one home.** A table, a list of more than three values, or a process of three or more
   steps should appear once; short instructional copies and template/instance pairs may repeat.
2. **Prose links to a machine-readable contract and never restates it.** It covers only what the
   contract cannot express: rationale, invariants, units, ownership, policy.
3. **A generated view is never hand-edited.** It carries a header naming what generates it, and
   regenerating it produces no diff. An ordered, immutable-once-applied sequence - migrations - is
   changelog-shaped; the specification is the current shape.
4. **Write the least that is true.** No history or account of how you got there, in documents or
   code comments.
5. **Code names the record, not the reverse.** A comment beside constrained code names the ADR or
   quirk that governs it. A document names code only where it must, as a quirk does; the reference
   goes stale.
6. **Cite a decision record as `ADR-NNNN`**, and another repository's record by a link. A citation
   says as little about the record as it can, and is fixed in the same commit as a change to the
   record that makes it untrue.

## Deliberately not here

Absent on purpose, so that adding any of them later is a decision rather than a drift. Each entry
says where its facts go meanwhile, so that an agent holding one does not invent a home for it:

- **A decisions index** (`docs/decisions/README.md`) - each record's status is in its front matter.
- **A deviations register** (`docs/quirks.md`) - a skill states its own exceptions, and the
  specification states the repository's.
- **A glossary** - a term used precisely is defined where it is first used, in the skill or the
  specification.
- **A sources manifest** (`docs/sources/`) - external documents are cited by link where they are
  used, not cached.
- **An archive** - nothing came across that is kept without being migrated.
- **A plan-note template** - the backlog is short; a plan note starts from the plan entry.
- **A `CLAUDE.md` alias** - Claude Code reads `AGENTS.md` itself.
- **A separate technical-debt file** - debt is a `debt` tag in the plan.
- **An issue tracker**, until the backlog outgrows a file - roughly 20-30 open items.
- **Community health files** - `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` - until people
  other than the owner contribute regularly.
- **`RELEASING.md`** and a **runbook file** - a release procedure or runbook is a how-to.
- **Tutorials and an FAQ** - both go stale fast. Write a how-to instead, and file each answer where
  the table above says.

## Adding a new kind of document

Write a fact down only if it will be read more than once and cannot be found by looking at the code,
configuration or layout. A new document needs a **distinct content, mutability and audience** from
everything in the artefacts table; sharing all three makes it a section or tag in the other. The
checker warns about a shared triple. Two files holding different facts of one kind, such as two
directories' `README.md` files, leave the warning.

Two exceptions, each marked in its purpose cell. An `**Alias**` only points at another artefact,
exists because a tool or reader looks for that path, and takes that artefact's properties. A file a
tool loads into every session, such as `AGENTS.md`, is `**Loaded every session**`. If it passes, add
it to the layout, artefacts and lifecycle tables in the same commit. A map that omits an artefact is
worse than no map, because it is believed.
