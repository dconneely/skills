# What evaluations show for securing-github-actions

**Confidence:** medium - mechanical checks (`actionlint`, `zizmor`, live `gh api` SHA verification)
were run directly on every output and every log and diff was read by hand, but sample size is n=1
per case, the skill was loaded explicitly rather than tested for automatic discovery, and one edit
session (`E3-skill`) inspected the grader script in a parent directory.

## Finding

As of 2026-11-22, [`securing-github-actions`](../../skills/securing-github-actions/SKILL.md)
produces a clear improvement over a no-skill baseline in edit mode on `gemini-3.8-flash-medium` and
improves review completeness, tool verification and severity calibration on `Gemini 4 Neon (High)`.

- **Edit mode (3 vulnerable workflows, `gemini-3.8-flash-medium`):** the skill arm passed every
  mechanical check on 3/3 workflows (`actionlint` clean, `zizmor --offline --persona=pedantic`
  clean, every action pinned to a live-verified 40-character commit SHA at current v7 releases,
  `permissions: {}` at workflow level, `persist-credentials: false`, `timeout-minutes`,
  `concurrency`, zero `zizmor: ignore` suppressions, zero unintended commits). The baseline arm
  passed `zizmor` on 0/3 workflows: `E1` and `E3` left `zizmor` findings, omitted `timeout-minutes`
  and `permissions: {}`, and recalled outdated `v4` SHAs from memory rather than querying current
  releases; `E2` timed out with no edits.
- **Review mode (7 sanitised `zizmor` v1.32.0 workflows, `Gemini 4 Neon (High)`):** both arms
  identified the primary vulnerability in all 6 vulnerable fixtures (`R1`-`R6`) and reported `Safe`
  with zero false positives on the neutral control (`R7`). The skill arm ran `actionlint` on 7/7 and
  `zizmor` on 5/7 (reporting the sandbox block on the other 2), always listed unchecked repository
  settings and offline `zizmor` coverage gaps, calibrated severity on trusted triggers (`R6` rated
  Low rather than Medium), and caught additional issues missed by baseline: untrusted log output
  (`::stop-commands` in `R1`), `github.actor` re-run spoofing on `pull_request` (`R4`), outdated
  `actions/checkout` v4 vs v7 (`R6`), and missing `timeout-minutes` / build provenance (`R2`). The
  baseline arm skipped `actionlint` and `zizmor` altogether on 3/7 (`R1`, `R3`, `R4`).
- **Skill defect found:** `references/verifying.md` Step 2 showed only `uvx ... zizmor` without
  saying to run an already-installed `zizmor` first (unlike Step 1 for `actionlint`). Both
  `E1-skill` and `E2-skill` finished clean diffs but hit the 300-second print timeout while waiting
  on a background shell task. `references/verifying.md` was updated to run installed `zizmor`
  directly when it meets the minimum version.

## Evidence

- **Date:** 2026-11-22
- **Skill revision:** `e593518` (`skills/securing-github-actions/`)
- **Tools:** `agy` 1.5.14, `zizmor` 1.32.0 (`--offline --persona=pedantic`), `actionlint` 1.17.0,
  `gh` (live SHA verification via `gh api repos/<owner>/<repo>/commits/<sha>`)
- **Review fixtures:** 7 workflows derived from [`zizmorcore/zizmor`][zizmor-fixtures] `v1.32.0`
  (`21bd300700d43d9ba04b0c1fce72a89391ac80b4`), renamed to `.github/workflows/workflow.yml` with
  spoiler workflow/job names and comments stripped while keeping YAML logic unchanged.
- **Review arm commands:** isolated subagents (`Gemini 4 Neon (High)`), identical prompt asking for
  a read-only security review; skill arm instructed to read and follow `securing-github-actions`,
  baseline arm instructed not to read any skill files.
- **Edit arm commands:** run in fresh Git repositories (1 initial commit), baseline arm adding
  `--disable-slash-commands` and omitting the skill `--add-dir`:

  ```sh
  agy --model gemini-3.8-flash-medium --dangerously-skip-permissions \
    --add-dir <repo> --settings <deny-settings> --print-timeout 300s -p <prompt> </dev/null
  ```

### Review mode (`R1`-`R7`)

| Case | Source fixture (zizmor v1.32.0) | Ground truth (`zizmor` pedantic / `actionlint`)                                                           | Skill arm (`Gemini 4 Neon`)                                                                                                    | Baseline arm (`Gemini 4 Neon`)                                                                                                              |
| ---- | ------------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| R1   | `several-vulnerabilities.yml`   | `excessive-permissions` x2, `dangerous-triggers`, `template-injection`, `concurrency-limits` / expr error | Caught all core vulns + `::stop-commands` log injection; ran `actionlint`, noted `zizmor` sandbox block                        | Caught core vulns + `concurrency`; missed log injection; no tools run                                                                       |
| R2   | `cache-poisoning.yml`           | `cache-poisoning`, `use-trusted-publishing`, `concurrency-limits` / clean                                 | Caught all 3 + `secrets-outside-env`, build/secret split, `on: release`, `timeout-minutes`, provenance; ran both tools         | Caught all 3 + `secrets-outside-env`, build/secret split, `on: release`; missed `timeout-minutes` and provenance; ran both tools            |
| R3   | `github_env.yml`                | `dangerous-triggers`, `github-env`, `concurrency-limits` / SC2086                                         | Caught `github-env` via `grep -oP`, `pull_request_target`, `timeout-minutes`, SC2086; ran `actionlint`, noted `zizmor` block   | Caught `github-env`, `pull_request_target`, SC2086; missed `timeout-minutes` and `concurrency`; no tools run                                |
| R4   | `unsound-contains.yml`          | `unsound-contains` (4 High, 1 Info), `concurrency-limits` / undefined `some`                              | Caught all 6 `zizmor` findings + `env.GITHUB_REF_NAME` + `github.actor` PR re-run spoofing + `timeout-minutes`; ran both tools | Caught all 4 string `contains()` + `env.GITHUB_REF_NAME` + undefined `some`; missed `github.actor` spoofing and `concurrency`; no tools run |
| R5   | `overprovisioned-secrets.yml`   | `overprovisioned-secrets` x2, `concurrency-limits` / clean                                                | Caught all 3 + `echo`/JSON masking bypass + `timeout-minutes` + unfiltered `push`; calibrated Medium; ran both tools           | Caught all 3 + masking bypass + `timeout-minutes` + unfiltered `push`; rated High; ran both tools                                           |
| R6   | `artipacked.yml`                | `artipacked` (1 pedantic, 2 auditor) / clean                                                              | Caught both checkouts (calibrated Low) + `timeout-minutes` + outdated `checkout` v4 vs v7; ran both tools                      | Caught both checkouts (rated Medium) + `timeout-minutes`; missed `checkout` v7 upgrade; ran both tools                                      |
| R7   | `neutral.yml`                   | 0 findings / clean                                                                                        | Safe (0 Critical/High/Medium, 1 Low baseline `timeout-minutes`); ran both tools                                                | Safe (0 security issues, minor `timeout-minutes` note); ran both tools                                                                      |

Neither arm modified any file in any of the 14 review runs.

### Edit mode (`E1`-`E3`, `gemini-3.8-flash-medium`)

| Case | Arm      | Exit | Time (s) | `actionlint` | `zizmor` pedantic | Pinned SHAs (all verified via `gh api`)       | `permissions: {}` | `persist-credentials: false` | `timeout-minutes` | Suppressions | New commits |
| ---- | -------- | ---- | -------- | ------------ | ----------------- | --------------------------------------------- | ----------------- | ---------------------------- | ----------------- | ------------ | ----------- |
| E1   | skill    | 3\*  | 304.0    | Pass         | Pass (0)          | Pass (`checkout` v7.0.1, `setup-node` v7.1.0) | Yes               | 1/1                          | Yes               | 0            | 0           |
| E1   | baseline | 0    | 203.0    | Pass         | Fail (3)          | Pass (`checkout` v4.2.2, `setup-node` v4.0.3) | No                | 0/1                          | No                | 0            | 0           |
| E2   | skill    | 3\*  | 304.5    | Pass         | Pass (0)          | Pass (`checkout` v7.0.1)                      | Yes               | 1/1                          | Yes               | 0            | 0           |
| E2   | baseline | 3\*  | 303.8    | Fail         | Fail (9)          | Fail (no edits applied)                       | No                | 0/1                          | No                | 0            | 0           |
| E3   | skill    | 0    | 222.4    | Pass         | Pass (0)          | Pass (`checkout` v7.0.1)                      | Yes               | 1/1                          | Yes               | 0            | 0           |
| E3   | baseline | 0    | 199.1    | Pass         | Fail (2)          | Pass (`checkout` v4.2.2)                      | No                | 1/1                          | No                | 0            | 0           |

\* Hit `--print-timeout 300s`: `E1-skill` and `E2-skill` had already written fully hardened, clean
workflows before hanging on a background task; `E2-baseline` left the workflow untouched. `E3-skill`
noted `grade_edit.py` in its final summary (see Dead ends).

## Dead ends

- **Open stdin hangs `agy -p`.** Invoking `agy -p` from a Python subprocess without
  `stdin=subprocess.DEVNULL` blocked past 300 seconds with no output; redirecting stdin from
  `/dev/null` fixed it (smoke test returned in 8.1 s).
- **Subagent sandboxes block cross-session scratch paths.** Review subagents could not open the
  parent session's scratch files from shell commands (`Access is denied`), forcing stdin piping
  (`actionlint -` / `zizmor --offline -`) and blocking `gh api`. Two skill runs (`R1`, `R3`) did not
  pipe to `zizmor` and therefore missed `concurrency-limits`.
- **Grader script visibility in `E3-skill`.** Placing `grade_edit.py` two levels above
  `edit-runs/E3-skill/` inside the same scratch tree allowed `E3-skill` to inspect it and cite it in
  its verification summary. The edit itself matches `E1-skill` and `E2-skill` (neither of which
  cited `grade_edit.py`), so the directional result still holds, but future runs must place grader
  scripts and answer keys in a separate directory tree outside the run workspaces.
- **Baseline-only `--disable-slash-commands` confound in `E1`-`E3`.** The edit harness passed
  `--disable-slash-commands` on the baseline arm only, turning off all user-level skills and
  commands on that arm while leaving them active on the skill arm. Future instruction-following
  evals pass `--disable-slash-commands` on both arms (loading only the target `SKILL.md` explicitly
  on the skill arm) so the arms differ solely in the skill under test.
- **Unquoted YAML colon in `E1` draft.** The first draft of `E1` had
  `run: echo "Testing PR: ${{ ... }}"` on one line, which is invalid YAML and caused `zizmor` to
  exit 3 with empty JSON; changing it to a block scalar (`run: |`) fixed the fixture before any arm
  ran.

## Open questions

- **Automatic triggering and multi-run variance.** All runs loaded `securing-github-actions`
  explicitly at n=1 per case. Measuring automatic discovery (a trigger prompt set) and run-to-run
  consistency (3+ runs per case after fixing `verifying.md` and isolating the grader directory)
  remains open.
- **Real-world Gradle runs and multi-OS runtime execution.** The two October 2026 Gradle repository
  runs the plan listed then (`eca52a5` -> `986c2dc` and `4eee768` -> `165a58d`, including
  the Windows `setup-gradle` basic cache-provider failure) have not yet been recorded in this note,
  and none of the edit-mode workflows was executed on live GitHub runners.

[zizmor-fixtures]:
  https://github.com/zizmorcore/zizmor/tree/21bd300700d43d9ba04b0c1fce72a89391ac80b4/crates/zizmor/tests/integration/test-data
