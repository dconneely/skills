---
ownership: authored
adaptedFrom: https://github.com/nuelcyoung/asd-ste100/tree/3fe2ccb51b1a98fb8d40aa88ec448575b8439ddb
license: MIT
copyright: "2026 Nuel Young Chukwunalu"
modified: "Rewritten from the source's meaning-first workflow, adding proposition inventories, unsafe-substitution examples and explicit preservation of actors, temporal meaning and terminology. Full terms in ../LICENCE."
---

# Meaning and terminology

## Inventory the source

Before rewriting, identify each claim and its qualifications:

- Who acts, on what object, and at what time?
- Is the sentence a fact, possibility, capability, permission, recommendation or obligation?
- What conditions, exceptions, exclusions and sequence constraints apply?
- Which quantities, units, identifiers and literal strings must remain unchanged?
- Does the evidence show a mechanism, one experimental result or a production guarantee?

Keep this inventory internal unless the user asks for review evidence.

## Reject unsafe substitutions

Compare the original and replacement meanings in context. A simpler word is not necessarily an
equivalent word. Preserve these distinctions:

| Source meaning                  | Unsafe change                                      |
| ------------------------------- | -------------------------------------------------- |
| `should investigate`            | `must investigate` or an unqualified command       |
| `may have returned erased data` | `returned erased data` or `can return erased data` |
| data loss                       | a decrease in data quantity                        |
| a demonstrated remedy in a test | a deployed production fix                          |
| an optional refactor            | a prerequisite                                     |
| revision allocation             | transaction commit                                 |
| deletion of a live entity       | erasure of personal values from audit history      |
| removal of an export file       | deletion of the entity or erasure of its history   |

Do not remove a quantifier because its exact number is unknown. A variable quantity is not
permission to invent a number. Do not remove an object from a transitive verb to avoid an unverified
term. Restructure, use an evidenced project term, or retain and flag the word.

## Preserve actors and temporal meaning

Active voice is useful only when the source identifies the actor. Do not introduce "the team", "the
platform" or "you" as an actor without evidence. A passive recommendation must not become an
imperative if that strengthens its force.

Keep past possibilities distinct from general capabilities. Keep proposed work distinct from
completed work. Keep an earlier materialised result distinct from a fresh query of past state.

## Establish terminology

Use a small table when the document has competing names or important distinctions:

| Concept                               | Term            | Source and status                               |
| ------------------------------------- | --------------- | ----------------------------------------------- |
| Snapshot of record state              | record snapshot | Project documentation; candidate technical noun |
| Removal of personal historical values | audit erasure   | Project documentation; distinct from deletion   |

Use the project's actual definitions. These examples are not formally approved terminology. One name
per concept does not mean one name for different concepts. Never let a generic synonym rule override
domain distinctions.

## Check the complete result

Compare every source proposition with the output. Confirm that nothing was added, removed,
strengthened or weakened. Recheck all numbers and literal strings separately.

Read the output as a document. Keep clear short noun phrases intact. Avoid repetitive sentence
frames, unnecessary definitions and chains of "of". Split long sentences without deleting facts. Do
not claim that these stylistic preferences are numbered STE rules without checking the source.
