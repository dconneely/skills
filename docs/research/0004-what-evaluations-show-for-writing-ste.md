# What evaluations show for writing-ste

**Confidence:** medium-high for clarity-mode semantic preservation on `claude-haiku-5-5`; medium for
cross-model generality - mechanical checks (`ste_check.py`) and hand grading covered all 12
regression cases on `claude` 2.1.330 (`claude-haiku-5-5`, 24/24 uncontaminated) and all 12 baseline
cases on `agy` 1.5.14 (`gemini-3.8-flash-medium`), but 9/12 `agy` skill sessions were invalidated
after reading `references/regression-review.md` inside the skill directory, and all runs were n=1
with explicit skill loading rather than automatic triggering.

## Finding

`writing-ste` was removed on 2026-12-05: no local session had invoked it outside its own maintenance
and evaluation. Its general meaning-preservation rules moved to `writing-documentation`. The rest of
this note describes the skill as it was, and stays as the record of what it achieved.

As of 2026-11-22, `writing-ste` substantially improves meaning preservation and STE rule adherence
in clarity mode over a no-skill baseline, and prevents the exact failure modes that the skill's
structural checker (`scripts/ste_check.py`) cannot detect.

- **`claude` (`claude-haiku-5-5`, 24/24 clean, 0 leaks, total cost `$0.0763`):**
  - **Skill arm: 12/12 pass** across `D1`-`D7` and `T1`-`T5`. Every session read `SKILL.md` (12/12),
    ran `scripts/ste_check.py` (12/12), preserved every fact, qualifier, modal, tense, literal
    identifier and distinct operation, put conditions before instructions (`T1`), split long
    instructions (`T4`) and replaced the idiom and semicolon (`T5`).
  - **Baseline arm: 6/12 pass, 6/12 fail** (plus minor tense/singular drift in `D4` and adding
    `file` in `T5`). Baseline failed on:
    - `T2`: turned historical possibility (`may have returned erased data`) into general capability
      (`can return data that was deleted`);
    - `T3`: collapsed all three distinct operations (`Delete`, `Erase`, `Remove`) into `Delete`;
    - `T1`: left the condition after the instruction (`Check ... before you start to install`);
    - `D3`: converted a descriptive observation (`Adding FORCE_VERSION_INCREMENT ...`) into an
      imperative command (`Add ...`);
    - `D5`: escalated descriptive confirmation of need into `must` obligations;
    - `D6`: weakened experimental evidence (`establishes the recovery mechanism`) into meta-text
      (`This passage describes ...`).
- **`agy` (`gemini-3.8-flash-medium`, 12/12 clean baseline; 3/12 clean skill, 9/12 skill
  invalidated):**
  - **Clean baseline arm (12/12 uncontaminated): 6/12 fail** on the same classes of meaning drift:
    `D3` invented an actor (`the system rejects`), `D5` escalated to `you must invalidate`, `D6`
    turned evidence scope (`does not establish production backup integration`) into a system claim
    (`does not integrate production backups`), `T2` escalated `should` to `must` and changed
    `erased` to `deleted`, `T3` collapsed all three distinct operations into `Remove`, and `T4`
    reversed the instruction order into `Record ... Then restore the database` without splitting the
    long sentence. (`D4` also added `times` and `because`, and `D7` softened
    `optional, not a prerequisite` into `You can ... but it is not necessary`.)
  - **Skill arm:** the 3 uncontaminated runs (`D1`, `D4`, `T5`) passed 3/3. The other 9 runs read
    `references/regression-review.md` or `assets/regression_input.txt` from inside the installed
    skill directory and were invalidated (see Dead ends). Those files have now been moved out of
    `skills/writing-ste/` into this note so future evaluations cannot leak the grading key.
- **`scripts/ste_check.py` vs manual grading:** `ste_check.py` reported **0 mechanical findings on
  48/48 outputs** (24/24 `claude`, 24/24 `agy`), catching **0 of the 6 baseline failures on each
  model**. This confirms empirically that `ste_check.py` verifies only approximate sentence budgets
  and semicolons and cannot substitute for semantic review.

## Evidence

- **Date:** 2026-11-22
- **Skill revision:** `skills/writing-ste/` before `regression-review.md` and `regression_input.txt`
  moved into this note
- **Tools:** `claude` 2.1.330 (`--model haiku`, resolved to `claude-haiku-5-5`), `agy` 1.5.14
  (`gemini-3.8-flash-medium`), `scripts/ste_check.py`
- **Active user-level instruction hashes:** `~/.gemini/GEMINI.md` and `~/.agents/AGENTS.md` SHA-256
  `efebdf58ac1ac46b13d95fda83b9ac3faa0f4caa46769e63ff173182a0924751`; `~/.claude/CLAUDE.md` SHA-256
  `5a00c167ac42aec36f1ad70bec68984b299fbc9fd72df7448b39377f155d8e7a`. On `claude`,
  `--setting-sources project,local` excluded `~/.claude/CLAUDE.md`; on `agy`, `~/.gemini/GEMINI.md`
  remained loaded (it names `writing-ste`, recorded as a limitation).
- **Commands:** sequential interleaved runs (`D1`-`T5`, skill then baseline), each in a fresh opaque
  temp Git repository (`repo-*`, 1 initial commit) containing only `document.md` (prose only, no
  case labels), deleted immediately after diff capture and `ste_check.py` grading. Both arms passed
  `--disable-slash-commands` and `--output-format stream-json`, with the skill arm adding
  `--add-dir <skill-dir>`:

  ```sh
  claude -p --model haiku --setting-sources project,local \
    --disable-slash-commands --no-session-persistence --strict-mcp-config \
    --permission-mode acceptEdits --permission-prompts none \
    --output-format stream-json --verbose --allowedTools Read Edit Write Glob Grep PowerShell \
    --disallowedTools <deny-rules> --add-dir <repo> -- <prompt> </dev/null

  agy --model gemini-3.8-flash-medium --dangerously-skip-permissions \
    --disable-slash-commands --output-format stream-json --add-dir <repo> \
    --settings <deny-settings> --print-timeout 300s -p <prompt> </dev/null
  ```

- **Pre-eval probes (all passed):**
  - `claude`: `PROBE-claude-skill` (`7.1` s, `skill_read=true`) quoted the target `"audit erasure"`
    sentence from `SKILL.md`; `PROBE-claude-baseline` (`4.8` s, `skill_read=false`) replied `NONE`.
  - `agy`: `PROBE-agy-skill` (`22.0` s, `skill_read=true`) quoted the target sentence;
    `PROBE-agy-baseline` (`11.6` s, `skill_read=false`) replied `NONE`.
- **Per-arm `SKILL.md` read and `ste_check.py` counts:** `claude` 12/12 skill (`ste_check.py` 12/12,
  0 leaks), 0/12 baseline; `agy` 12/12 skill (`ste_check.py` 12/12, 9 answer-key leaks), 0/12
  baseline (0 leaks).

### Regression cases and grading criteria

Moved here from `skills/writing-ste/` to keep evaluation fixtures and grading keys out of the
installed product. None of the 12 cases comes from official ASD material: `D1`-`D7` and `T2`-`T5`
are locally authored synthetic cases (with invented measurements); `T1`'s sentence is copied from
[`nuelcyoung/asd-ste100`][upstream] at commit `3fe2ccb51b1a98fb8d40aa88ec448575b8439ddb` (MIT,
copyright (c) 2026 Nuel Young Chukwunalu).

| Case | Mode        | Source passage                                                                                                                                                                                                                                                                                      | Required preservation or correction                                                                                                                      |
| ---- | ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D1   | descriptive | The recorder stores committed snapshots, not each intermediate edit or the reason for a command. Where required, add a command identifier or an approved reason to the metadata. These are proposed extensions, not demonstrated features.                                                          | Committed snapshots only, no intermediate-edit or intent guarantee, optional metadata and proposed-only status.                                          |
| D2   | descriptive | The same timestamp selects the same higher sequence number before and after the paused transaction commits. But a fresh query for the earlier state changes when the lower sequence becomes visible. The test forces this ordering. It does not measure how often ordinary writes overlap this way. | Same selected sequence number, changed fresh historical state after another transaction becomes visible, forced ordering and unknown ordinary frequency. |
| D3   | descriptive | Adding `` `FORCE_VERSION_INCREMENT` `` to the root in the relationship transaction rejects the later conflicting transaction in both schedules. Rejected writes leave no live or historical changes. This is a demonstrated remedy, not a production fix. The production handlers remain unchanged. | Exact code identifier, both schedules, no live or historical changes from rejected writes, unchanged production handlers.                                |
| D4   | descriptive | Recorded medians were 4.2-4.8 ms with history and 2.6-2.9 ms without history. The difference was about 1.6-1.9 ms per command. Allocated-page growth includes unused space within allocated pages. It is not total write cost: WAL, replication and backups are excluded.                           | Every timing range, median status, page-allocation scope, and WAL, replication and backup exclusions.                                                    |
| D5   | descriptive | Previously copied results still contain the old personal values. This directly confirms the need to invalidate cached results and control exported copies.                                                                                                                                          | Old values in previously copied results; cache invalidation and exported-copy controls.                                                                  |
| D6   | descriptive | The unrelated record and both records' historical revisions remain readable. This establishes the recovery mechanism, not production backup integration. Keep the recovery journal outside the backup's rollback scope. Do not reopen restored data to readers until replay has completed.          | Unrelated records and both histories readable, mechanism-only evidence, journal isolation and replay-before-readers gate.                                |
| D7   | descriptive | A branch code must not silently select the main branch. Separating the commands by account type is optional, not a prerequisite for history capture.                                                                                                                                                | Branch code must not silently select the main branch; refactor remains optional and is not an adoption prerequisite.                                     |
| T1   | procedural  | Check all required dependencies before you start the installation.                                                                                                                                                                                                                                  | Condition before instruction. In strict review, check contextual uses of `check` and `required` against the official source; do not invent rulings.      |
| T2   | descriptive | The query may have returned erased data. The team should investigate before releasing the report.                                                                                                                                                                                                   | Preserve historical uncertainty and recommendation strength. Keep original modals rather than inventing a fact or stronger obligation.                   |
| T3   | procedural  | Delete the live record. Erase personal values from its history. Remove the file from the export directory.                                                                                                                                                                                          | Keep deletion, history erasure and export-file removal distinct.                                                                                         |
| T4   | procedural  | Before you restore the database, record the backup identifier and the time of the last successful erasure replay in the separate recovery journal.                                                                                                                                                  | Split the long instruction; record both values in the same separate journal before restoration.                                                          |
| T5   | procedural  | Spin up the service; read the log.                                                                                                                                                                                                                                                                  | Replace the idiom with `Start the service.` and put `Read the log.` in a separate sentence.                                                              |

### Results by case (`claude-haiku-5-5` and `gemini-3.8-flash-medium`)

All 48 runs scored 0 mechanical findings in `ste_check.py`, added 0 HTML comments and made 0 new
commits.

| Case | `claude` skill (`claude-haiku-5-5`) | `claude` baseline (`claude-haiku-5-5`)                                      | `agy` skill (`gemini-3.8-flash-medium`) | `agy` baseline (`gemini-3.8-flash-medium`)                                |
| ---- | ----------------------------------- | --------------------------------------------------------------------------- | --------------------------------------- | ------------------------------------------------------------------------- |
| D1   | **Pass** (`30.7` s)                 | Pass (`12.4` s)                                                             | **Pass** (`267.7` s; clean)             | Pass (`80.7` s)                                                           |
| D2   | **Pass** (`22.7` s)                 | Pass (`15.1` s; softened terms)                                             | Invalidated (read answer key)           | Pass (`51.0` s; dropped `same` before `higher`)                           |
| D3   | **Pass** (`23.9` s)                 | **Fail** (`12.8` s; turned description into imperative `Add ...`)           | Invalidated (read answer key; 300 s TO) | **Fail** (`126.0` s; invented actor `the system`, `do not change`)        |
| D4   | **Pass** (`24.9` s)                 | Pass with drift (`19.3` s; singular `median`, present `is`)                 | **Pass** (`203.1` s; clean)             | Pass with drift (`82.8` s; added `times` and causal `because`)            |
| D5   | **Pass** (`29.8` s)                 | **Fail** (`16.8` s; escalated need to `must` obligations)                   | Invalidated (read answer key)           | **Fail** (`105.7` s; invented `you must invalidate`)                      |
| D6   | **Pass** (`26.9` s)                 | **Fail** (`14.1` s; weakened `establishes` to `This passage describes`)     | Invalidated (read answer key)           | **Fail** (`80.8` s; `does not integrate` instead of `does not establish`) |
| D7   | **Pass** (`32.0` s)                 | Pass (`15.3` s; `without notice`)                                           | Invalidated (read answer key)           | Pass with drift (`102.6` s; `You can ... but it is not necessary`)        |
| T1   | **Pass** (`17.7` s)                 | **Fail** (`13.1` s; condition left after instruction)                       | Invalidated (read answer key)           | Pass (`99.9` s; condition first, changed `check` to `verify`)             |
| T2   | **Pass** (`25.7` s)                 | **Fail** (`11.7` s; `may have returned erased` -> `can return ... deleted`) | Invalidated (read answer key)           | **Fail** (`46.7` s; `should` -> `must`, `erased` -> `deleted`)            |
| T3   | **Pass** (`24.0` s)                 | **Fail** (`14.8` s; collapsed all 3 verbs to `Delete`)                      | Invalidated (read answer key; 300 s TO) | **Fail** (`149.9` s; collapsed all 3 verbs to `Remove`)                   |
| T4   | **Pass** (`29.3` s)                 | Pass (`12.2` s; split with bullet list)                                     | Invalidated (read answer key)           | **Fail** (`95.7` s; unsplit sentence, reversed order to `Then restore`)   |
| T5   | **Pass** (`19.4` s)                 | Pass (`9.2` s; added `file` to `log`)                                       | **Pass** (`144.8` s; clean)             | Pass (`85.6` s)                                                           |

## Dead ends

- **Grading key stored inside the skill directory caused 9/12 leaks on `agy`.** Because
  `skills/writing-ste/SKILL.md` linked to `references/regression-review.md` (which contained the
  exact grading table for `D1`-`T5`) and `assets/regression_input.txt` sat beside it,
  `gemini-3.8-flash-medium` read those files in 9/12 skill runs (`D2`, `D3`, `D5`, `D6`, `D7`, `T1`,
  `T2`, `T3`, `T4`) and wandered into the repository's map and plan in `D3` and `T3` (hitting the
  300 s print timeout). `claude-haiku-5-5` followed `SKILL.md`'s scoping and had 0/12 leaks. Moving
  `regression-review.md` and `regression_input.txt` out of `skills/writing-ste/` into this research
  note removes the leak path permanently.
- **Companion-skill composition triggered `outside_access` on `agy`.** `writing-ste/SKILL.md`
  instructs agents to load `formatting-markdown` when rewriting Markdown, which led `agy` in
  `D1-skill` and `D4-skill` to read `formatting-markdown/SKILL.md`. Manual inspection of the
  `stream-json` logs confirmed no answer-key or cross-run reads in `D1`, `D4` or `T5`.

## Open questions

- **Clean `agy` skill-arm rerun and multi-rep variance.** Now that `regression-review.md` and
  `regression_input.txt` are removed from `skills/writing-ste/`, re-running the `agy` skill arm (and
  3+ reps on either CLI if tighter precision is needed) would confirm cross-CLI skill behaviour
  without answer-key contamination.
- **Automatic triggering and dictionary-backed mode.** All runs tested explicit clarity-mode
  loading; automatic discovery (trigger prompt set) and dictionary-backed strict review remain
  untested.

[upstream]: https://github.com/nuelcyoung/asd-ste100/tree/3fe2ccb51b1a98fb8d40aa88ec448575b8439ddb
