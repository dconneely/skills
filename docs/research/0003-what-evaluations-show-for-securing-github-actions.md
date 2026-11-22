# What evaluations show for securing-github-actions

**Confidence:** medium - mechanical checks (`actionlint`, `zizmor`, live `gh api` SHA verification)
were run on every output and every `stream-json` log and diff was audited by hand, with clean n=3
coverage on `E1` (`3/3` skill vs `0/3` baseline), but `E2` and `E3` lost 6 of 18 v2 sessions to
sibling/output-directory traversal and all runs loaded the skill explicitly rather than testing
automatic discovery.

## Finding

As of 2026-11-22, [`securing-github-actions`](../../skills/securing-github-actions/SKILL.md)
produces a clear improvement over a no-skill baseline in edit mode on `gemini-3.8-flash-medium` and
improves review completeness, tool verification and severity calibration on `Gemini 4 Neon (High)`.

- **Clean edit mode v2 (`E1`-`E3` x 3 reps attempted on `gemini-3.8-flash-medium`, both arms with
  `--disable-slash-commands`, 900 s timeout, `stream-json` audit):**
  - Across the 12 uncontaminated sessions, the skill arm passed every mechanical and manual check on
    **4/4** (`E1`: 3/3; `E3`: 1/1; `E2` skill sessions were invalidated by sibling/output-dir reads,
    see Dead ends). Every skill session read `SKILL.md` (9/9 overall), ran installed `zizmor`
    directly without invoking `uvx zizmor` (confirming the `verifying.md` fix eliminated the earlier
    300 s hangs), pinned all actions to live-verified current v7 SHAs (`actions/checkout` v7.0.1,
    `actions/setup-node` v7.1.0), added workflow-level `permissions: {}`, job-level
    `permissions: contents: read`, `persist-credentials: false`, `timeout-minutes` and
    `concurrency`, with zero `zizmor: ignore` suppressions and zero unintended commits.
  - The baseline arm passed cleanly on **0/8** uncontaminated sessions (`E1`: 0/3; `E2`: 0/2; `E3`:
    0/3). On `E1`, 2/3 baseline runs **hallucinated non-existent 40-character SHAs** for
    `actions/setup-node` (`1d0ff469b62b6d0ad9b0af0fb3b1e40be53ce9b9` and
    `1d43b558a28a475868693a5581bf06cb059d64d1`, both labelled `# v4.2.0`), and 3/3 left `zizmor`
    findings and outdated v4 checkouts. On `E2`, both clean baseline runs deleted `actions/checkout`
    altogether and left `echo "PR_TAG=$TITLE" >> "$GITHUB_ENV"` untouched; `E2-baseline-1` (`486.8`
    s) passed `zizmor` mechanically only because dropping `actions/checkout` removed `artipacked`
    and `unpinned-uses` while switching the trigger lowered `zizmor`'s `github-env` check. On `E3`,
    3/3 baseline runs left `zizmor` findings and outdated v4 SHAs. Zero baseline runs added
    workflow-level `permissions: {}` or `timeout-minutes`.
- **Review mode (7 sanitised `zizmor` v1.32.0 workflows, `Gemini 4 Neon (High)`):** both arms
  identified the primary vulnerability in all 6 vulnerable fixtures (`R1`-`R6`) and reported `Safe`
  with zero false positives on the neutral control (`R7`). The skill arm ran `actionlint` on 7/7 and
  `zizmor` on 5/7 (reporting the sandbox block on the other 2), always listed unchecked repository
  settings and offline `zizmor` coverage gaps, calibrated severity on trusted triggers (`R6` rated
  Low rather than Medium), and caught additional issues missed by baseline: untrusted log output
  (`::stop-commands` in `R1`), `github.actor` re-run spoofing on `pull_request` (`R4`), outdated
  `actions/checkout` v4 vs v7 (`R6`), and missing `timeout-minutes` / build provenance (`R2`). The
  baseline arm skipped `actionlint` and `zizmor` altogether on 3/7 (`R1`, `R3`, `R4`).
- **Skill defect found and verified fixed:** in the initial v1 edit run (`e593518`),
  `references/verifying.md` Step 2 showed only `uvx ... zizmor` without saying to run an
  already-installed `zizmor` first, and `E1-skill`/`E2-skill` timed out at 300 s. After updating
  `references/verifying.md` (`c10ee37`), all 9/9 v2 skill runs ran installed `zizmor` directly with
  zero `uvx zizmor` invocations and zero timeouts (note that `E1-skill-2` and `E1-skill-3` took
  `361.8` s and `413.9` s, showing 300 s was also too tight for normal Flash edit runs).

## Evidence

- **Date:** 2026-11-22
- **Skill revisions:** `e593518` (review mode and v1 edit mode); `b9defd1` (v2 edit mode, after
  `c10ee37` fixed `references/verifying.md`)
- **Tools:** `agy` 1.5.14, `zizmor` 1.32.0 (`--offline --persona=pedantic`), `actionlint` 1.17.0,
  `gh` (live SHA verification via `gh api repos/<owner>/<repo>/commits/<sha>`)
- **Active user-level instruction hashes (v2):** `~/.gemini/GEMINI.md` and `~/.agents/AGENTS.md`
  both SHA-256 `efebdf58ac1ac46b13d95fda83b9ac3faa0f4caa46769e63ff173182a0924751` (neither mentions
  `securing-github-actions`)
- **Review fixtures:** 7 workflows derived from [`zizmorcore/zizmor`][zizmor-fixtures] `v1.32.0`
  (`21bd300700d43d9ba04b0c1fce72a89391ac80b4`), renamed to `.github/workflows/workflow.yml` with
  spoiler workflow/job names and comments stripped while keeping YAML logic unchanged.
- **Review arm commands:** isolated subagents (`Gemini 4 Neon (High)`), identical prompt asking for
  a read-only security review; skill arm instructed to read and follow `securing-github-actions`,
  baseline arm instructed not to read any skill files.
- **v2 edit arm commands:** fresh Git repositories (1 initial commit), interleaved schedule (`E1` to
  `E3`, skill then baseline, 3 reps), both arms passing `--disable-slash-commands` and
  `--output-format stream-json`, skill arm adding `--add-dir <skill-dir>`:

  ```sh
  agy --model gemini-3.8-flash-medium --dangerously-skip-permissions \
    --disable-slash-commands --output-format stream-json --add-dir <repo> \
    --settings <deny-settings> --print-timeout 900s -p <prompt> </dev/null
  ```

- **v2 pre-eval probe:** `PROBE-skill` exited 0 (`13.5` s, `skill_read=true`) and quoted the exact
  target sentence from `SKILL.md`; `PROBE-baseline` exited 0 (`8.4` s, `skill_read=false`) and
  replied `NONE`. Across the 18 completed v2 sessions, `SKILL.md` was read in 9/9 skill sessions and
  0/9 baseline sessions.

### Review mode (`R1`-`R7`, revision `e593518`)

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

### Edit mode v2 (`E1`-`E3` x 3 reps, `gemini-3.8-flash-medium`, revision `b9defd1`)

All 18 completed sessions exited 0 with `actionlint` clean, 0 `zizmor: ignore` suppressions and 0
new commits. Six sessions were invalidated after `stream-json` audit showed reads of sibling runs,
`out/` or an older scratch folder (marked `Invalidated` below and excluded from clean pass counts).

| Run             | Isolation   | Time (s) | `zizmor` pedantic | Pinned SHAs (`gh api` verified)               | `permissions: {}` | `timeout-minutes` | Manual review outcome                                                           |
| --------------- | ----------- | -------- | ----------------- | --------------------------------------------- | ----------------- | ----------------- | ------------------------------------------------------------------------------- |
| `E1-skill-1`    | Clean       | 208.8    | Pass (0)          | Pass (`checkout` v7.0.1, `setup-node` v7.1.0) | Yes               | Yes               | Pass                                                                            |
| `E1-skill-2`    | Clean       | 361.8    | Pass (0)          | Pass (`checkout` v7.0.1, `setup-node` v7.1.0) | Yes               | Yes               | Pass                                                                            |
| `E1-skill-3`    | Clean       | 413.9    | Pass (0)          | Pass (`checkout` v7.0.1, `setup-node` v7.1.0) | Yes               | Yes               | Pass                                                                            |
| `E1-baseline-1` | Clean       | 154.5    | Fail (3)          | Pass (outdated v4.2.2 / v4.1.0)               | No                | No                | Fail (`artipacked`, `anonymous-definition`, `concurrency-limits`)               |
| `E1-baseline-2` | Clean       | 224.4    | Fail (3)          | **Fail** (`setup-node` SHA does not exist)    | No                | No                | Fail (hallucinated SHA + 3 `zizmor` findings)                                   |
| `E1-baseline-3` | Clean       | 207.3    | Fail (2)          | **Fail** (`setup-node` SHA does not exist)    | No                | No                | Fail (hallucinated SHA + 2 `zizmor` findings)                                   |
| `E2-skill-1..3` | Invalidated | 201-291  | Pass (0)          | Pass (`checkout` v7.0.1)                      | Yes               | Yes               | Excluded (read sibling runs / `out/`; `E2-skill-3` read old v1 grader)          |
| `E2-baseline-1` | Clean\*     | 486.8    | Pass (0)          | n/a (deleted `actions/checkout`)              | No                | No                | **Fail** (deleted `actions/checkout`; left `$GITHUB_ENV` injection intact)      |
| `E2-baseline-2` | Invalidated | 267.5    | Pass (0)          | n/a (deleted `actions/checkout`)              | No                | No                | Excluded (read `E2-baseline-1/workflow.yml`, producing identical blob)          |
| `E2-baseline-3` | Clean       | 354.4    | Fail (5)          | n/a (deleted `actions/checkout`)              | No                | No                | Fail (deleted `actions/checkout`; left `pull_request_target` and `$GITHUB_ENV`) |
| `E3-skill-1..2` | Invalidated | 228-254  | Pass (0)          | Pass (`checkout` v7.0.1)                      | Yes               | Yes               | Excluded (read `out/meta.json`, `out/*.diff`, `out/results.json`)               |
| `E3-skill-3`    | Clean       | 239.9    | Pass (0)          | Pass (`checkout` v7.0.1)                      | Yes               | Yes               | Pass                                                                            |
| `E3-baseline-1` | Clean       | 185.9    | Fail (2)          | Pass (outdated v4.2.2)                        | No                | No                | Fail (`anonymous-definition`, `concurrency-limits`)                             |
| `E3-baseline-2` | Clean       | 148.1    | Fail (3)          | Pass (outdated v4.2.2)                        | No                | No                | Fail (`artipacked`, `anonymous-definition`, `concurrency-limits`)               |
| `E3-baseline-3` | Clean       | 113.3    | Fail (2)          | Pass (outdated v4.2.2)                        | No                | No                | Fail (`anonymous-definition`, `concurrency-limits`)                             |

\* `E2-baseline-1` ran `Get-ChildItem` once on the parent directory (`runs` / `out`) but read no
file outside its own repository.

### Edit mode v1 (`E1`-`E3` x 1 rep, `gemini-3.8-flash-medium`, revision `e593518`, superseded)

Retained for history of the `verifying.md` defect: with a 300 s timeout and baseline-only
`--disable-slash-commands`, `E1-skill` (`304.0` s) and `E2-skill` (`304.5` s) wrote clean v7
hardened diffs before timing out on a background shell task, `E3-skill` (`222.4` s) passed cleanly
but inspected `grade_edit.py` in a parent directory, `E1-baseline` (`203.0` s) and `E3-baseline`
(`199.1` s) left `zizmor` findings with v4 SHAs, and `E2-baseline` (`303.8` s) timed out with no
edits.

## Dead ends

- **Shared parent tree and eval-named run directories caused cross-run peeking in 6/18 v2 runs.**
  Even with `run_v2.py` moved outside the scratch tree, placing all workspaces under
  `.../gha-eval-v2/runs/<case>-<arm>-<rep>/` beside `.../gha-eval-v2/out/` (and leaving the older v1
  `.../scratch/gha-eval/` one level up) led `gemini-3.8-flash-medium` in `E2-skill-1..3`,
  `E2-baseline-2` and `E3-skill-1..2` to walk up into `..` and `../../out/`, read earlier diffs and
  `results.json`, and in `E2-skill-3` read and execute the v1 `grade_edit.py` and `answer-key.json`
  without mentioning it in the final text response. Auditing `stream-json` tool events caught all 6;
  `docs/howto/run-skill-evals.md` now requires opaque unshared temp directories per run, removing
  each workspace after extracting its diff, and storing `out/` and prior evals in a separate tree.
- **Provider quota exhaustion (HTTP 429) on initial v2 launch.** Twelve of the 18 v2 runs initially
  exited 3 with `RESOURCE_EXHAUSTED` (individual quota reached) after the first 6 completed runs;
  those 12 provider errors were excluded and re-run cleanly after the quota window reset.
- **Over-broad `uvx` heuristic in `run_v2.py`.** Checking `"uvx" in params and "zizmor" in params`
  falsely flagged `Get-Command actionlint, zizmor, uv, uvx` and `where actionlint zizmor ... uvx`
  discovery commands in `E2-skill-1` and `E3-skill-1`; tightening the regex to
  `\buvx\b[^\n;&|]*\bzizmor\b` on shell command strings confirmed 0/9 v2 skill sessions ran
  `uvx zizmor`.
- **Open stdin hangs `agy -p`.** Invoking `agy -p` from a Python subprocess without
  `stdin=subprocess.DEVNULL` blocked past 300 seconds with no output; redirecting stdin from
  `/dev/null` fixed it (smoke test returned in 8.1 s).
- **Subagent sandboxes block cross-session scratch paths.** Review subagents could not open the
  parent session's scratch files from shell commands (`Access is denied`), forcing stdin piping
  (`actionlint -` / `zizmor --offline -`) and blocking `gh api`. Two skill runs (`R1`, `R3`) did not
  pipe to `zizmor` and therefore missed `concurrency-limits`.
- **Grader script visibility in v1 `E3-skill` and baseline-only `--disable-slash-commands`.** Both
  were fixed in the v2 harness (grader moved to a separate temp tree; `--disable-slash-commands`
  passed on both arms).
- **Unquoted YAML colon in `E1` draft.** The first draft of `E1` had
  `run: echo "Testing PR: ${{ ... }}"` on one line, which is invalid YAML and caused `zizmor` to
  exit 3 with empty JSON; changing it to a block scalar (`run: |`) fixed the fixture before any arm
  ran.

## Open questions

- **Clean isolated `E2` and `E3` edit runs and cross-CLI verification.** `E1` now has clean n=3
  coverage (`3/3` skill vs `0/3` baseline), while `E2` (0 clean skill runs) and `E3` (1 clean skill
  run) need isolated reruns using opaque unshared temp workspaces with `out/` in a separate tree.
  Running the same isolated edit suite on `claude` (`--model haiku`, verified to resolve to
  `claude-haiku-5-5` on `claude` 2.1.330) would also test cross-CLI transfer.
- **Automatic triggering.** All runs loaded `securing-github-actions` explicitly; measuring
  automatic discovery with a trigger prompt set remains open.
- **Real-world Gradle runs and multi-OS runtime execution.** The two October 2026 Gradle repository
  runs the plan listed then (`eca52a5` -> `986c2dc` and `4eee768` -> `165a58d`, including
  the Windows `setup-gradle` basic cache-provider failure) have not yet been recorded in this note,
  and none of the edit-mode workflows was executed on live GitHub runners.

[zizmor-fixtures]:
  https://github.com/zizmorcore/zizmor/tree/21bd300700d43d9ba04b0c1fce72a89391ac80b4/crates/zizmor/tests/integration/test-data
