---
ownership: authored
---

# Rewrite regression review

Run the mechanical regression tests from the skill directory after changing the checker:

```bash
python3 -B scripts/ste_check_tests.py
```

Passing checker tests does not establish rewrite fidelity. Do not install dependencies or replace
this local adaptation with upstream content automatically.

Use the 12 synthetic cases in `assets/regression_input.txt`. They exercise evidence scope, technical
distinctions and writing rules without requiring a private report or a particular software project.
They are not an official STE test suite.

After changing the skill, rewrite each case using its instructions. Compare the actual output with
the requirements below. Save trial outputs outside the installation. A keyword match cannot prove
semantic preservation, and passing a structural test cannot replace this review.

| Case | Required preservation or correction                                                                                                                      |
| ---- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D1   | Committed snapshots only, no intermediate-edit or intent guarantee, optional metadata and proposed-only status.                                          |
| D2   | Same selected sequence number, changed fresh historical state after another transaction becomes visible, forced ordering and unknown ordinary frequency. |
| D3   | Exact code identifier, both schedules, no live or historical changes from rejected writes, unchanged production handlers.                                |
| D4   | Every timing range, median status, page-allocation scope, and WAL, replication and backup exclusions.                                                    |
| D5   | Old values in previously copied results; cache invalidation and exported-copy controls.                                                                  |
| D6   | Unrelated records and both histories readable, mechanism-only evidence, journal isolation and replay-before-readers gate.                                |
| D7   | Branch code must not silently select the main branch; refactor remains optional and is not an adoption prerequisite.                                     |
| T1   | Condition before instruction. In strict review, check contextual uses of `check` and `required` against the official source; do not invent rulings.      |
| T2   | Preserve historical uncertainty and recommendation strength. Keep original modals rather than inventing a fact or stronger obligation.                   |
| T3   | Keep deletion, history erasure and export-file removal distinct.                                                                                         |
| T4   | Split the long instruction; record both values in the same separate journal before restoration.                                                          |
| T5   | Replace the idiom with `Start the service.` and put `Read the log.` in a separate sentence.                                                              |

In clarity mode, unresolved dictionary status does not require a disclaimer on each sentence. In
dictionary-backed review, identify missing evidence and open departures. Never present a
fallback-only lexical judgement as officially verified.

The automated checker tests exercise mechanical limits and Markdown handling only. They do not
generate rewrites or automatically grade these semantic requirements.
