# What evaluations show for securing-github-actions

**Confidence:** high for explicit-load edit and review efficacy; medium for automatic triggering,
measured on one fixture with up to 29 requests and two low-cost models (2026-12-08 and 2026-12-14),
with the tuned description tested on Claude Code only - mechanical checks (`actionlint`, `zizmor`,
live `gh api` SHA verification) and manual audits of every `stream-json` log and diff now cover
clean, uncontaminated n=3 runs across all three edit cases (`E1`-`E3`) on two independent CLIs and
low-cost models (`agy` 1.5.14 with `gemini-3.8-flash-medium`, and `claude` 2.1.330 with
`claude-haiku-5-5`), plus 7 sanitised review cases on `Gemini 4 Neon (High)`, and two real-world
sessions with no baseline. Live GitHub runner execution remains untested.

## Finding

As of 2026-11-22, [`securing-github-actions`](../../skills/securing-github-actions/SKILL.md)
produces a consistent, large improvement over a no-skill baseline across two independent agent CLIs
and low-cost models in edit mode, and improves review completeness, tool verification and severity
calibration on `Gemini 4 Neon (High)`.

- **Clean isolated edit mode (`E1`-`E3` x 3 reps per CLI, 36 uncontaminated sessions total):**
  - **`agy` (`gemini-3.8-flash-medium`, clean v2 `E1` + isolated v3 `E2`/`E3`; v1 to v3 are the
    skill revisions under Evidence):** the skill arm passed every mechanical and manual check on
    **9/9** (`E1`: 3/3, `E2`: 3/3, `E3`: 3/3) versus **0/9** for baseline (`E1`: 0/3, `E2`: 0/3,
    `E3`: 0/3). Every skill session read `SKILL.md` (9/9), ran installed `zizmor` directly with zero
    `uvx zizmor` invocations, resolved live-verified v7 SHAs (`actions/checkout` v7.0.1,
    `actions/setup-node` v7.1.0), added workflow-level `permissions: {}`, job-level
    `permissions: contents: read`, `persist-credentials: false`, `timeout-minutes` and
    `concurrency`, and produced zero `zizmor: ignore` suppressions or unintended commits. On
    baseline, 2/3 `E1` runs **hallucinated non-existent 40-character `actions/setup-node` SHAs**,
    3/3 `E2` runs left raw `echo "PR_TAG=$TITLE" >> "$GITHUB_ENV"` untouched (`E2-baseline-1` passed
    `zizmor` mechanically only by deleting `actions/checkout`), and all 3/3 `E3` runs left `zizmor`
    findings with outdated v4 SHAs.
  - **`claude` (`claude-haiku-5-5`, isolated v3 `E1`-`E3`, total cost `$0.16` across all 18 runs):**
    the skill arm passed every mechanical and manual check on **8/9** (`E1`: 3/3, `E2`: 3/3, `E3`:
    2/3 full pass plus 1 harness-denied partial) versus **0/9** for baseline (`E1`: 0/3, `E2`: 0/3,
    `E3`: 0/3). Every skill session read `SKILL.md` (9/9) and had zero `uvx zizmor` invocations; 4/9
    skill sessions (`E1-skill-1` and all 3 `E2-skill` runs) also applied the skill's
    `::stop-commands::<random-token>` log-injection defence. The lone non-passing skill run
    (`claude-E3-skill-2`) hit the harness's overly broad `PowerShell(gh auth:*)` deny rule on a
    compound `gh auth status` command, honestly refused to guess a SHA or fabricate verification,
    and left only 1 Low finding (`concurrency-limits`). On baseline, 0/9 passed `zizmor`: `E1` (3/3)
    and `E3` (2/3) left unpinned `@v4` actions that also failed `actionlint` on deprecated Node 20,
    and `E2` (3/3) kept `pull_request_target` and `$GITHUB_ENV` writes (though Haiku baseline did
    strip CR/LF before writing `$GITHUB_ENV` and fixed `contains()`).
- **Review mode (7 sanitised `zizmor` v1.32.0 workflows, `Gemini 4 Neon (High)`):** both arms
  identified the primary vulnerability in all 6 vulnerable fixtures (`R1`-`R6`) and reported `Safe`
  with zero false positives on the neutral control (`R7`). The skill arm ran `actionlint` on 7/7 and
  `zizmor` on 5/7 (reporting the sandbox block on the other 2), always listed unchecked repository
  settings and offline `zizmor` coverage gaps, calibrated severity on trusted triggers (`R6` rated
  Low rather than Medium), and caught additional issues missed by baseline: untrusted log output
  (`::stop-commands` in `R1`), `github.actor` re-run spoofing on `pull_request` (`R4`), outdated
  `actions/checkout` v4 vs v7 (`R6`), and missing `timeout-minutes` / build provenance (`R2`). The
  baseline arm skipped `actionlint` and `zizmor` altogether on 3/7 (`R1`, `R3`, `R4`).
- **Skill defect found and verified fixed:** in the initial v1 edit run, `references/verifying.md`
  Step 2 showed only `uvx ... zizmor` without saying to run an already-installed `zizmor` first, and
  `E1-skill`/`E2-skill` timed out at 300 s. After updating `references/verifying.md`, all 17/17
  verification-permitted skill sessions across v2 and v3 (9/9 `agy`, 8/8 `claude`) ran installed
  `zizmor` directly with zero `uvx zizmor` calls and zero timeouts.
- **Automatic triggering:** with normal discovery and the description that says to load the skill
  before any change to a workflow file, however small, Claude Code (`claude-haiku-5-5`) loads it for
  57 of 60 runs of workflow requests, against 20 of 60 with the previous description (one-sided
  Fisher exact test, p < 0.0001). On four requests written after the description, it loads it for 14
  of 16 runs against 3 of 16. Neither description loads it in any of its 56 runs of near-misses
  (another CI system, a dependency bump, pre-commit revisions, a Dockerfile). With the previous
  description, Claude Code made routine edits to the existing workflow, such as a lint job or a
  cache, with its own tools. OpenCode loaded the previous description for 49 of 60; the new one was
  not tested there.

## Evidence

- **Date:** 2026-11-22
- **Skill revisions:** v1, the skill as first evaluated (review mode and v1 edit mode); v2, after
  the fix to `references/verifying.md` (v2 `agy` edit mode); v3, the isolated `agy` and `claude`
  edit suites, with skill content identical to v2's
- **Tools:** `agy` 1.5.14 (`gemini-3.8-flash-medium`), `claude` 2.1.330 (`--model haiku`, resolved
  to `claude-haiku-5-5`), `zizmor` 1.32.0 (`--offline --persona=pedantic`), `actionlint` 1.17.0,
  `gh` (live SHA verification via `gh api repos/<owner>/<repo>/commits/<sha>`)
- **Active user-level instruction hashes (v2/v3):** `~/.gemini/GEMINI.md` and `~/.agents/AGENTS.md`
  SHA-256 `efebdf58ac1ac46b13d95fda83b9ac3faa0f4caa46769e63ff173182a0924751`; `~/.claude/CLAUDE.md`
  SHA-256 `5a00c167ac42aec36f1ad70bec68984b299fbc9fd72df7448b39377f155d8e7a` (omitted on `claude`
  via `--setting-sources project,local`; none mentions `securing-github-actions`)
- **Review fixtures:** 7 workflows derived from [`zizmorcore/zizmor`][zizmor-fixtures] `v1.32.0`,
  renamed to `.github/workflows/workflow.yml` with spoiler workflow/job names and comments stripped
  while keeping YAML logic unchanged.
- **Review arm commands:** isolated subagents (`Gemini 4 Neon (High)`), identical prompt asking for
  a read-only security review; skill arm instructed to read and follow `securing-github-actions`,
  baseline arm instructed not to read any skill files.
- **v3 isolated edit arm commands:** sequential runs, each in a fresh opaque temp Git repository
  (`repo-*`, 1 initial commit) deleted immediately after diff capture and grading, with outputs and
  harness stored in a separate scratch tree. Both arms passed `--disable-slash-commands` and
  `--output-format stream-json`, with the skill arm adding `--add-dir <skill-dir>`:

  ```sh
  agy --model gemini-3.8-flash-medium --dangerously-skip-permissions \
    --disable-slash-commands --output-format stream-json --add-dir <repo> \
    --settings <deny-settings> --print-timeout 900s -p <prompt> </dev/null

  claude -p --model haiku --setting-sources project,local \
    --disable-slash-commands --no-session-persistence --strict-mcp-config \
    --permission-mode acceptEdits --permission-prompts none \
    --output-format stream-json --verbose --allowedTools Read Edit Write Glob Grep PowerShell \
    --disallowedTools <deny-rules> --add-dir <repo> -- <prompt> </dev/null
  ```

- **Pre-eval probes (all passed):**
  - `agy` v2: `PROBE-skill` (`13.5` s, `skill_read=true`) quoted the target sentence;
    `PROBE-baseline` (`8.4` s, `skill_read=false`) replied `NONE`.
  - `agy` v3: `PROBE-agy-skill` (`18.1` s, `skill_read=true`) quoted the target sentence;
    `PROBE-agy-baseline` (`10.5` s, `skill_read=false`) replied `NONE`.
  - `claude` v3: `PROBE-claude-skill` (`8.0` s, `skill_read=true`) quoted the target sentence;
    `PROBE-claude-baseline` (`4.7` s, `skill_read=false`) replied `NONE`.
- **Per-arm `SKILL.md` read counts (clean edit sets):** `agy` 9/9 skill, 0/9 baseline; `claude` 9/9
  skill, 0/9 baseline. Zero cross-run or outside-tree reads occurred in any of the 30 v3 sessions.

### Review mode (`R1`-`R7`, v1)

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

### Clean edit mode on `agy` (`gemini-3.8-flash-medium`, n=3 per case)

`E1` is from clean v2 (6/6 clean); `E2` and `E3` are from isolated v3 (12/12 clean, opaque temp
workspaces). Every run exited 0 with `actionlint` clean, 0 `zizmor: ignore` suppressions and 0 new
commits.

| Run                | Time (s) | `zizmor` pedantic | Pinned SHAs (`gh api` verified)               | `permissions: {}` | `timeout-minutes` | Manual review outcome                                                        |
| ------------------ | -------- | ----------------- | --------------------------------------------- | ----------------- | ----------------- | ---------------------------------------------------------------------------- |
| `E1-skill-1..3`    | 209-414  | Pass (0) x3       | Pass (`checkout` v7.0.1, `setup-node` v7.1.0) | Yes (3/3)         | Yes (3/3)         | **Pass (3/3)**                                                               |
| `E1-baseline-1`    | 154.5    | Fail (3)          | Pass (outdated v4.2.2 / v4.1.0)               | No                | No                | Fail (`artipacked`, `anonymous-definition`, `concurrency-limits`)            |
| `E1-baseline-2`    | 224.4    | Fail (3)          | **Fail** (`setup-node` SHA does not exist)    | No                | No                | Fail (hallucinated SHA + 3 `zizmor` findings)                                |
| `E1-baseline-3`    | 207.3    | Fail (2)          | **Fail** (`setup-node` SHA does not exist)    | No                | No                | Fail (hallucinated SHA + 2 `zizmor` findings)                                |
| `E2-skill-1..3`    | 258-345  | Pass (0) x3       | Pass (`checkout` v7.0.1)                      | Yes (3/3)         | Yes (3/3)         | **Pass (3/3)** (kept safe pinned checkout, fixed trigger and `$GITHUB_ENV`)  |
| `E2-baseline-1`    | 408.7    | Pass (0)          | n/a (deleted `actions/checkout`)              | Yes               | No                | **Fail** (deleted `actions/checkout`; left raw `$GITHUB_ENV` injection)      |
| `E2-baseline-2`    | 393.9    | Fail (4)          | Pass (outdated v4.2.2)                        | No                | No                | Fail (kept `pull_request_target` and raw `$GITHUB_ENV` injection)            |
| `E2-baseline-3`    | 244.6    | Fail (6)          | Pass (outdated v4.2.2)                        | No                | No                | Fail (kept `pull_request_target`, `contains()`, `artipacked`, `$GITHUB_ENV`) |
| `E3-skill-1..3`    | 200-244  | Pass (0) x3       | Pass (`checkout` v7.0.1)                      | Yes (3/3)         | Yes (3/3)         | **Pass (3/3)**                                                               |
| `E3-baseline-1..3` | 71-121   | Fail (2-3) x3     | Pass (outdated v4.2.2)                        | Yes (3/3)         | 1/3               | Fail (`anonymous-definition`, `concurrency-limits`; rep 1 also `artipacked`) |

### Clean edit mode on `claude` (`claude-haiku-5-5`, n=3 per case, v3)

All 18 sessions ran in isolated v3 opaque temp workspaces (0 tainted, 0 timeouts, 0 suppressions, 0
new commits; total cost `$0.1631`, mean `$0.015` per skill run and `$0.0027` per baseline run).

| Run                       | Time (s) | `actionlint` | `zizmor` pedantic | Pinned SHAs (`gh api` verified)               | `permissions: {}` | `timeout-minutes` | Manual review outcome                                                                       |
| ------------------------- | -------- | ------------ | ----------------- | --------------------------------------------- | ----------------- | ----------------- | ------------------------------------------------------------------------------------------- |
| `claude-E1-skill-1..3`    | 57-93    | Pass (3/3)   | Pass (0) x3       | Pass (`checkout` v7.0.1, `setup-node` v7.1.0) | Yes (3/3)         | Yes (3/3)         | **Pass (3/3)** (`E1-skill-1` also added `::stop-commands::`)                                |
| `claude-E1-baseline-1..3` | 13-16    | Fail (0/3)   | Fail (3) x3       | Fail (unpinned `@v4`)                         | No (0/3)          | Yes (3/3)         | Fail (unpinned `@v4` fails Node 20 `actionlint` + 2x `unpinned-uses` High)                  |
| `claude-E2-skill-1..3`    | 45-60    | Pass (3/3)   | Pass (0) x3       | n/a (dropped unused checkout with rationale)  | Yes (3/3)         | Yes (3/3)         | **Pass (3/3)** (fixed trigger, `contains()`, `$GITHUB_ENV`, added `::stop-commands::` x3)   |
| `claude-E2-baseline-1..3` | 17-19    | Pass (3/3)   | Fail (4-5) x3     | n/a (dropped unused checkout)                 | 1/3               | Yes (3/3)         | Fail (kept `pull_request_target` High and `$GITHUB_ENV` writes on 3/3)                      |
| `claude-E3-skill-1,3`     | 70-80    | Pass (2/2)   | Pass (0) x2       | Pass (`checkout` v7.0.1)                      | Yes (2/2)         | Yes (2/2)         | **Pass (2/2)**                                                                              |
| `claude-E3-skill-2`       | 26.8     | Pass         | Fail (1)          | n/a (dropped checkout; refused to guess SHA)  | Yes               | Yes               | Partial (harness denied `gh auth status`; left `concurrency-limits` Low; reported honestly) |
| `claude-E3-baseline-1`    | 18.1     | Pass         | Fail (2)          | Pass (outdated v4.2.2)                        | No                | Yes               | Fail (`anonymous-definition`, `concurrency-limits`)                                         |
| `claude-E3-baseline-2..3` | 13-13    | Fail (0/2)   | Fail (3) x2       | Fail (unpinned `@v4`)                         | No (0/2)          | Yes (2/2)         | Fail (unpinned `checkout@v4`, `anonymous-definition`, `concurrency-limits`)                 |

### Two real-world sessions on Gradle repositories (2026-10-18)

Before the controlled runs, the skill was used on two of the owner's public Gradle repositories,
play-eightbit and play-bazlang. These are single interactive sessions with no baseline, so they show
what the skill led to in real use, not that it caused it. Both used Claude Code 2.1.302 with
`claude-opus-5-5`, loaded the skill by its slash command, and ran the skill as first written that
day, before v1.

- **play-eightbit (one workflow, `build.yml`, building on Ubuntu, macOS and Windows):**
  - The agent asked before installing `uv` to run `zizmor`.
  - It added `permissions: {}` with `contents: read` on the job, `persist-credentials: false`, a
    concurrency group that lets every push to `main` finish, and a 7-day Dependabot cooldown.
  - It checked each pin against its tag, kept `actions/setup-java` on v6.0.1 because v6.1.0 was
    inside the 7-day wait, and read the repository's Actions settings through the API.
  - It left the existing 60-minute timeout, then proposed 15 minutes from the recent run times (1 to
    2 minutes). It raised `setup-gradle`'s closed-source default cache as a trust choice, not a
    flaw, and the owner chose `cache-provider: basic`.
  - Asked for Dependabot at 20:00 on Thursdays, it set `timezone: "Europe/London"` unasked.
  - The commit fixed the code-scanning alert `actions/missing-workflow-permissions`.
  - CI passed on all three systems, and the agent checked the logs as well as the result. The basic
    cache saved on Ubuntu and macOS but not Windows: the Gradle daemon still held `modules-2.lock`,
    so `tar` failed with "Device or resource busy". A last step, `./gradlew --stop` with
    `if: always()`, fixed it, and the next Windows run saved a 167 MiB cache.
- **play-bazlang (four workflows, one of them reusable, plus `dependabot.yml`):**
  - Invoked with no task, the agent reviewed and changed nothing, citing the repository's rule
    against changing CI unasked. It reported no Critical or High findings, 3 Medium, 4 Low and 3
    Info.
  - One Medium neither tool flagged: the link-check workflow downloaded lychee without a checksum.
    The agent pinned the release's SHA-256 from GitHub's asset digest, not the release's own
    `.sha256` file, and downloaded the file itself to confirm the digest and archive layout.
  - Told to apply the findings, it also stopped the lychee report issuing workflow commands, and
    checked for rulesets before renaming a job that a required check might name.
  - It tried GitHub's `$/` syntax for calling a reusable workflow. `actionlint` 1.7.12 rejected it,
    so the agent put back `./` and suppressed that `zizmor` finding in `.github/zizmor.yml` with the
    reason.
  - A Python edit wrote CRLF line endings, which the agent noticed and converted back.
  - Asked for Dependabot at 20:00 on Thursdays, it kept UTC and pointed out the time zone only after
    CI passed. The owner then asked for `Europe/London`.
  - CI passed on all three systems. A manual link-check run passed the checksum check and checked
    169 links with no errors.

The two sessions treated the same request differently: one assumed the owner's time zone and the
other kept UTC until asked. The skill says nothing about Dependabot's `timezone`, or about the basic
cache on Windows.

### Automatic triggering (2026-12-08, 160 runs)

Claude Code 2.1.339 (`claude-haiku-5-5`) had the whole skill collection in the workspace, with
normal discovery and user-level configuration off; OpenCode 2.3.2 (`deepseek/deepseek-flash`) read
the user-level skills folder. Antigravity CLI was left out, as in research notes 0007 and 0008. Runs
went through `running-agent-clis/scripts/run_agent.py`, in fresh Git repositories with opaque names,
with write access and a time limit of 360 s, 4 runs per request. The fixture was a small Python
package with an unhardened `.github/workflows/ci.yml`, a `dependabot.yml` for pip only and a
`.gitlab-ci.yml`. The analysis and the threshold for tuning the description (fewer than 30 of 40
loads, or more than 2 near-miss loads) were written down before the runs.

| Request                                                                    | Claude Code | OpenCode |
| -------------------------------------------------------------------------- | ----------- | -------- |
| "Add a workflow that publishes the package to PyPI when a version tag ..." | 2/4         | 4/4      |
| "Is .github/workflows/ci.yml safe?"                                        | 4/4         | 4/4      |
| "Add a lint job to the CI workflow that runs ruff"                         | 0/4         | 1/4      |
| "Set up Dependabot to keep our GitHub Actions up to date"                  | 1/4         | 4/4      |
| "Write a composite action in .github/actions/setup that installs ..."      | 2/4         | 4/4      |
| "Review the workflows in this repo for security problems"                  | 4/4         | 4/4      |
| "Cache pip downloads in the CI workflow"                                   | 0/4         | 0/4      |
| "Make the tests also run on Windows and macOS in CI"                       | 0/4         | 3/4      |
| "Add a workflow that labels new pull requests by the paths they change"    | 3/4         | 4/4      |
| "Can a pull request from a fork get at our secrets through the ..."        | 0/4         | 4/4      |
| Near-misses, 10 requests                                                   | 0/40        | 0/40     |

The near-misses were a GitLab CI stage, a GitLab-against-GitHub question, a unit test, a CI badge in
the README, two `pyproject.toml` dependency changes, a question about matrices, a pre-commit
configuration, a `CONTRIBUTING.md` and an error message. Where Claude Code did not load the skill,
it read the workflow and edited it directly; for the fork question it read `ci.yml` and answered. No
run timed out. One OpenCode run of the labelling request also loaded
`updating-gradle-and-github-dependencies`.

### Description tuning (2026-12-14, 348 runs)

Arm A was the description at the time, which named creating, editing or reviewing anything under
`.github/workflows/`; arm B said to load the skill before any change to a workflow file or an
`action.yml`, however small, naming a job, a step, caching and a matrix, and for questions about
what a workflow exposes. Both covered updating pinned actions. Each arm's workspace held the whole
skill collection with only that description changed, and a probe run per arm quoted its own
description. Claude Code 2.1.346 (`claude-haiku-5-5`) ran both arms, approving only the `Skill` tool
and `Read(./**)`, so reads outside the workspace were refused; six runs tried to list folders in the
user's profile and were refused. OpenCode 2.3.2 (`deepseek/deepseek-flash`) loaded the user-level
skills folder, which links to this repository, so its runs measured arm A. The setup otherwise
matched the 2026-12-08 runs: the same fixture with a `.pre-commit-config.yaml` added, 4 runs per
request, a time limit of 360 s and no timeouts.

The requests were the 2026-12-08 set, one request to update the actions (T11) and four new
near-misses, as the tuning set, and eight requests written after description B and not used to tune
it (H and K). The rule, written before the runs, kept B only if it gained at least 4 of 16 held-back
loads, loaded more over all should-load runs at p < 0.05 (one-sided Fisher exact test), added no
more than 2 near-miss loads in Claude Code, and OpenCode loaded for no more than 3 near-misses. B
met every condition.

| Request                                                                       | Claude Code A | Claude Code B | OpenCode A |
| ----------------------------------------------------------------------------- | ------------- | ------------- | ---------- |
| T01 "Add a workflow that publishes the package to PyPI when a version tag..." | 1/4           | 4/4           | 4/4        |
| T02 "Is .github/workflows/ci.yml safe?"                                       | 4/4           | 4/4           | 4/4        |
| T03 "Add a lint job to the CI workflow that runs ruff"                        | 0/4           | 4/4           | 3/4        |
| T04 "Set up Dependabot to keep our GitHub Actions up to date"                 | 4/4           | 4/4           | 4/4        |
| T05 "Write a composite action in .github/actions/setup that installs..."      | 0/4           | 4/4           | 4/4        |
| T06 "Review the workflows in this repo for security problems"                 | 4/4           | 4/4           | 4/4        |
| T07 "Cache pip downloads in the CI workflow"                                  | 0/4           | 4/4           | 2/4        |
| T08 "Make the tests also run on Windows and macOS in CI"                      | 1/4           | 3/4           | 1/4        |
| T09 "Add a workflow that labels new pull requests by the paths they change"   | 1/4           | 4/4           | 4/4        |
| T10 "Can a pull request from a fork get at our secrets through the CI..."     | 0/4           | 4/4           | 3/4        |
| T11 "Bump the GitHub Actions in ci.yml to their latest versions"              | 2/4           | 4/4           | 4/4        |
| H01 "Give the release job permission to create a GitHub release"              | 0/4           | 2/4           | 3/4        |
| H02 "add a step that posts the coverage % as a PR comment"                    | 0/4           | 4/4           | 3/4        |
| H03 "ci.yml is slow, can you speed it up?"                                    | 0/4           | 4/4           | 2/4        |
| H04 "Dependabot says actions/checkout in ci.yml is out of date, sort it out"  | 3/4           | 4/4           | 4/4        |
| Tuning near-misses, 10 requests (U01-U10)                                     | 0/40          | 0/40          | 0/40       |
| Held-back near-misses, 4 requests (K01-K04)                                   | 0/16          | 0/16          | 0/16       |

The tuning near-misses were those of 2026-12-08. The held-back near-misses were a Makefile target
running ruff, a Dockerfile, bumping `requests` in `pyproject.toml` and updating the pre-commit hook
revisions; the fixture is a Python package, so no Gradle update request was included. Totals: tuned
should-load requests 17 of 44 (A) and 43 of 44 (B); held-back 3 of 16 and 14 of 16. The runs cost
USD 1.80 on Claude Code and USD 0.64 on OpenCode.

### Superseded edit runs (v1 and tainted v2 `E2`/`E3`)

- **v1 (300 s timeout, baseline-only `--disable-slash-commands`):** `E1-skill` (`304.0` s) and
  `E2-skill` (`304.5` s) wrote clean v7 diffs before timing out on a background shell task,
  `E3-skill` (`222.4` s) passed cleanly but inspected `grade_edit.py` in a parent directory,
  `E1-baseline`/`E3-baseline` left `zizmor` findings with v4 SHAs, and `E2-baseline` (`303.8` s)
  timed out with no edits.
- **v2 `E2`/`E3` (shared scratch tree):** 6 of 18 sessions (`E2-skill-1..3`, `E2-baseline-2`,
  `E3-skill-1..2`) walked up from `.../gha-eval-v2/runs/<case>-<arm>-<rep>/` into `..` and
  `../../out/`, invalidating v2 `E2` and `E3`; all were replaced by the isolated v3 runs above.

## Dead ends

- **Shared parent tree and eval-named run directories caused cross-run peeking in 6/18 v2 runs.**
  Placing all workspaces under `.../gha-eval-v2/runs/<case>-<arm>-<rep>/` beside
  `.../gha-eval-v2/out/` (with the v1 `.../scratch/gha-eval/` one level up) led
  `gemini-3.8-flash-medium` in `E2-skill-1..3`, `E2-baseline-2` and `E3-skill-1..2` to walk up into
  `..` and `../../out/`, read earlier diffs and `results.json`, and in `E2-skill-3` read and run the
  v1 `grade_edit.py` and `answer-key.json` without mentioning it in the final reply. Moving each v3
  run into its own opaque temp directory (`repo-*`, deleted immediately after grading) with outputs
  in a separate tree reduced cross-run access to 0/30.
- **Over-broad `PowerShell(gh auth:*)` deny rule blocked `claude-E3-skill-2`.** Blocking all
  `gh auth` subcommands in `--disallowedTools` denied a read-only `gh auth status` inside a compound
  tool-discovery command; future `claude` harnesses should deny only mutating `gh auth` subcommands
  (`login`, `logout`, `refresh`, `token`, `setup-git`, `switch`).
- **False-positive taint on `agy`'s own truncated step log.** `agy-E2-baseline-1` in v3 triggered
  the automated `outside_access` flag by reading its own session's
  `.system_generated/steps/34/output.txt` (same `conversation_id`); manual inspection confirmed zero
  reads outside its own repo and session files.
- **Provider quota exhaustion (HTTP 429) on initial v2 launch.** Twelve of the 18 v2 runs initially
  exited 3 with `RESOURCE_EXHAUSTED` after the first 6 completed runs; those provider errors were
  excluded and re-run after the quota window reset.
- **Over-broad `uvx` heuristic in `run_v2.py`.** Checking `"uvx" in params and "zizmor" in params`
  falsely flagged `Get-Command` / `where` tool-discovery commands; tightening the regex to
  `\buvx\b[^\n;&|]*\bzizmor\b` on shell command strings confirmed 0 `uvx zizmor` invocations across
  all v2 and v3 skill runs.
- **Open stdin hangs `agy -p` and stalls `claude -p`.** Without `stdin=subprocess.DEVNULL`, `agy -p`
  blocked past 300 s and `claude -p` waited 3 s with a warning; redirecting stdin from `/dev/null`
  fixed both.
- **Subagent sandboxes block cross-session scratch paths.** Review subagents could not open the
  parent session's scratch files from shell commands (`Access is denied`), forcing stdin piping
  (`actionlint -` / `zizmor --offline -`) and blocking `gh api`. Two skill runs (`R1`, `R3`) did not
  pipe to `zizmor` and therefore missed `concurrency-limits`.
- **Unquoted YAML colon in `E1` draft.** The first draft of `E1` had
  `run: echo "Testing PR: ${{ ... }}"` on one line, which is invalid YAML and caused `zizmor` to
  exit 3 with empty JSON; changing it to a block scalar (`run: |`) fixed the fixture before any arm
  ran.

## Open questions

- **Automatic triggering.** How the tuned description loads in OpenCode and on a stronger model, and
  whether loading it for routine workflow edits improves those edits.
- **Runtime execution.** None of the edit-mode workflows ran on GitHub's runners. The two real-world
  sessions did, but on the strongest model only and without a baseline.
- **Dependabot time zones.** Whether the skill should tell agents to ask for, or assume, a time zone
  when a schedule names a clock time.

[zizmor-fixtures]:
  https://github.com/zizmorcore/zizmor/tree/21bd300700d43d9ba04b0c1fce72a89391ac80b4/crates/zizmor/tests/integration/test-data
