---
ownership: authored
---

# Provenance

This personal skill adapts the meaning-first workflow of
[nuelcyoung/asd-ste100](https://github.com/nuelcyoung/asd-ste100), version 0.5.0. The source
snapshot is pinned to commit `3fe2ccb51b1a98fb8d40aa88ec448575b8439ddb`. Its MIT notice is retained
in `LICENCE`.

## Licence Scope

The skill is distributed under the MIT licence in [`../LICENCE`](../LICENCE), including its local
adaptations, checker and tests. The retained copyright notice identifies the upstream author; it
does not attribute the locally authored additions to that author. Keep that notice and the
permission notice when redistributing copies or substantial portions.

This licence does not cover the official ASD-STE100 specification or dictionary. No such material is
bundled, and the upstream MIT licence does not grant rights to redistribute it.

## Local Adaptation

This is an edited local derivative, not an unchanged upstream installation. Its name is
`writing-ste` so the directory and discovery name agree and follow the local naming convention. Only
this derivative is installed; no second STE skill supplies competing instructions.

The local adaptation provides:

- Separate STE-inspired clarity and dictionary-backed review modes.
- Explicit protection for recommendations, historical uncertainty, unknown actors and literal
  content.
- Meaning preservation instead of automatic modal conversion, with spelling directed by the user.
- Unverified status for lexical examples without an identified official source.
- A read-only structural checker with separate procedural and descriptive sentence budgets and
  focused automated tests.

`dictionary-review.md` and `meaning-and-terminology.md` are locally maintained adaptations of the
upstream workflow, with source, licence and modification notices in their own YAML headers. This
provenance register is original local material. No reference is copied from the ASD specification.
The checker is local code, not an upstream checker.

## Official Material And Updates

ASD-STE100 is owned by ASD. This skill is not affiliated with or endorsed by ASD or STEMG, a
disclaimer worded as the upstream's is. Obtain the applicable official specification from
[ASD](https://www.asd-ste100.org/).

For updates, compare a new upstream revision with this pinned source and reapply the local policy
deliberately. Do not overwrite this directory with an upstream update. Run the checker tests after
changes.
