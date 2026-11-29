# Adopt the documentation kit

Worksheet for updating this repository's adoption of doc-kit from v0.13.0 to v0.14.2, as
`ADOPTING.md`'s "Updating an earlier adoption" says at v0.14.2. **Disposable** - delete it when the
update lands.

## The release adopted

v0.13.0, as ADR-0001 says: the doc-kit hooks' `rev` is `fd3f4e1`, v0.13.0's commit. The copied
record, research and how-to templates match v0.13.0, and are unchanged up to v0.14.2.

## Changes from v0.13.0 to v0.14.2

From the kit's `CHANGELOG.md` over those releases, and from comparing the kit with itself between
the two tags: the template map, the templates and the `AGENTS.md` stanza.

| Release | Change                                                                  | Touches here                                                                                                                                                                                                                                         | Action                                                                                           | Status |
| ------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ | ------ |
| 0.13.1  | Lifecycle: a `CHANGELOG.md` entry with each user-visible change         | `DOC-MAP.md` lifecycle row, which already says so                                                                                                                                                                                                    | None                                                                                             | -      |
| 0.14.0  | Stanza: log each user-visible change in `CHANGELOG.md`                  | `AGENTS.md` stanza, which lacks the line                                                                                                                                                                                                             | Add it                                                                                           | open   |
| 0.14.0  | Stanza: the line on citing records may go                               | `AGENTS.md` stanza, "Cite records as `ADR-NNNN`..."                                                                                                                                                                                                  | Drop it, as stock; the map's rule 6 says it                                                      | open   |
| 0.14.0  | A pinned hook's `rev` moves with the update                             | `.pre-commit-config.yaml`, doc-kit `rev` `fd3f4e1`                                                                                                                                                                                                   | Set it to v0.14.2, `506b541`                                                                     | open   |
| 0.14.1  | How-tos are procedures that recur                                       | `DOC-MAP.md` layout, artefacts and lifecycle rows ("across several places")                                                                                                                                                                          | Take the template's wording                                                                      | open   |
| 0.14.1  | A release procedure or runbook is a how-to                              | `DOC-MAP.md` "Deliberately not here", the `RELEASING.md` entry                                                                                                                                                                                       | Take the template's wording                                                                      | open   |
| 0.14.1  | Other fixes: `ADOPTING.md`, `ADOPTING-NOTES.md`, the skill, the checker | Nothing                                                                                                                                                                                                                                              | None                                                                                             | -      |
| 0.14.2  | Keep the scaffolding stock unless a fact here needs otherwise           | `DOC-MAP.md` layout: `spec.md` "one file", where stock says "an index once it grows"; the stock sentence on machine-readable specification members, missing; a paragraph calling `skills/` product, whose provenance rule `AGENTS.md` already states | Take the stock line and sentence; drop the paragraph, since the `skills/` row says it is product | open   |
| 0.14.2  | Other fixes: `ADOPTING.md`, the worksheet template, `docs/spec.md` §2.5 | Nothing: the `skills/` row's purpose already starts `**Product.**`                                                                                                                                                                                   | None                                                                                             | -      |
| -       | The update itself                                                       | ADR-0001 names v0.13.0, in its text and its link to the kit's records                                                                                                                                                                                | Name v0.14.2, with the owner's permission (accepted record)                                      | open   |

Kept, because a fact here needs it: the routing rows, layout, artefacts and lifecycle rows for the
artefacts not kept (quirks, glossary, sources, archive, decisions index, plan-note template,
`CLAUDE.md` alias) and the `skills/` product rows; the Flow without the decisions index; the stanza
without the quirks, archive and decisions-index lines; the "Deliberately not here" entries for those
artefacts; and the plan README's opening without the sentence pointing to the plan-note template.

## Before deleting this file

Everything above must have been applied or decided against, and ADR-0001 updated.
