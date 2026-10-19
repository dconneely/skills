---
ownership: authored
adaptedFrom: https://github.com/github/awesome-copilot/tree/df566343b3a685e821f8ebe8ea70a2a8eb8b857b/skills/github-actions-hardening
license: MIT
copyright: "GitHub, Inc."
modified: "New text adapting the source's procedure and guidance. Full terms in ../LICENCE."
---

# Reviewing Workflows

Read this when asked to review, audit or assess a workflow, or whether one is safe, without being
asked to change it. A review reports findings and proposed fixes; it changes no files.

## Contents

- Procedure
- Severity
- Report format

## Procedure

Work through every workflow and action definition in scope, in this order:

1. **Map triggers to trust.** For each `on:` trigger, find who can fire it and what token and
   secrets the job then holds, using the trigger table in [untrusted-input.md](untrusted-input.md).
   A fork `pull_request` runs with a read-only token and no secrets, so running untrusted code there
   is not dangerous on its own. The same holds for `pull_request_review` and
   `pull_request_review_comment` from a fork. GitHub's [events reference][events] gives each
   trigger's context, including [`pull_request_target`][pull-request-target] and
   [`workflow_run`][workflow-run].
2. **Find injection sinks.** List every `${{ }}` in a `run:` block, a `script:` field, and an action
   input, and resolve what each expression points to. Include writes to `$GITHUB_STEP_SUMMARY` and
   untrusted content printed to the log. See [untrusted-input.md](untrusted-input.md),
   [untrusted-input-additions.md](untrusted-input-additions.md), and
   [hardening-additions.md](hardening-additions.md).
3. **Check privileged triggers.** Find any `pull_request_target`, `workflow_run` or comment-driven
   job that checks out or executes fork-controlled code, including through install scripts, build
   tools, test suites, local actions (`uses: ./...`), `git fetch`, or `gh pr checkout`. Report any
   `allow-unsafe-pr-checkout`.
4. **Check conditions.** Find `if:` conditions that are always true, `contains()` given a string,
   and identity checks on `github.actor` alone, especially on jobs that approve, merge, or deploy.
5. **Audit `permissions:`.** Compare each job with the baseline and the minimal-permissions table in
   `SKILL.md`. GitHub's [`permissions` syntax][permissions] lists every scope, and says that a
   workflow which sets none gets the enterprise, organisation or repository default.
6. **Audit `uses:` references.** Check that each action and reusable workflow is pinned to a full
   commit SHA with a version comment that matches it, and is not archived. Resolve the current
   release with `gh api` rather than recalling it, as described in `SKILL.md`.
7. **Check secrets and outputs.** Look for secrets reaching jobs that run untrusted code or
   third-party tools they do not need, `toJSON(secrets)`, credentials written into the files,
   `set -x` or environment dumps near secrets, untrusted data written to `$GITHUB_ENV`,
   `$GITHUB_OUTPUT` or `$GITHUB_PATH`, `actions/checkout` without `persist-credentials: false`, and
   `insecure-external-code-execution` in `dependabot.yml`.
8. **Check the settings**, where you have access, as listed in
   [hardening-additions.md](hardening-additions.md). Otherwise list them as not checked.
9. **Run the checks read-only.** Run `actionlint` and `zizmor` as in [verifying.md](verifying.md),
   but without `zizmor --fix`. Merge their findings with your own, and say which check found each
   one.
10. **Report** in the format below.

Read the other references when a workflow uses what they cover: runners, caches and artifacts, OIDC,
reusable workflows, or an AI coding agent.

## Severity

- **Critical**: an outside contributor can run code with a write token or secrets in reach. For
  example, a privileged trigger that checks out and runs fork code, untrusted `${{ }}` in a `run:`
  block on a privileged trigger, a self-hosted runner that fork pull requests can reach, untrusted
  code run in a default-branch context that a release workflow's cache restores from, or an
  always-true condition or `github.actor` check that is the only gate on such a job.
- **High**: an exploitable supply-chain or token-scope problem. For example, a third-party action on
  a tag or branch, any action on `@main` or `@master`, an archived action, `permissions: write-all`,
  a write scope that no step uses, `allow-unsafe-pr-checkout`, `insecure-external-code-execution`,
  or a credential written into a committed file.
- **Medium**: a risk that needs a further condition or another weakness to exploit. For example, no
  `permissions:` block anywhere, a secret reachable by a same-repository pull request author,
  untrusted `${{ }}` in a `run:` block on an unprivileged trigger, credentials left by
  `actions/checkout` in a job that runs untrusted code, `toJSON(secrets)`, a release job that holds
  secrets alongside third-party tools it does not need, or **Allow GitHub Actions to create and
  approve pull requests** turned on without a workflow that needs it.
- **Low**: a gap in the baseline with little direct risk. For example, a GitHub-owned action on a
  tag, permissions granted at workflow level rather than per job, a job without `timeout-minutes`,
  credentials left by `actions/checkout` in a job that runs only trusted code, untrusted text
  written to a job summary or the log, or a version comment that does not match the pinned commit.
- **Info**: an observation, not a weakness. For example, a SHA pin without a version comment, or a
  pinned version behind the newest release that clears the cooldown.

Do not raise severity beyond what the trigger allows. Reserve Critical for workflows that an outside
contributor can fire with a write token or secrets in reach.

## Report Format

1. **Summary.** The files reviewed and a count of findings at each severity. If there are none, say
   so and list what was checked: triggers, injection sinks, privileged triggers, conditions,
   permissions, action references, secrets and outputs, settings, `actionlint` and `zizmor`. Name
   any settings that were not checked.
2. **Findings, grouped by issue type rather than by file.** For each finding give:
   - the severity and a one-line title;
   - the file and line, and the trigger;
   - the offending lines, quoted exactly;
   - the risk in plain terms: what an attacker does and what they gain;
   - for Critical and High findings, a corrected YAML snippet that keeps the author's step names,
     indentation and structure and changes only what fixes the finding;
   - the confidence: High, Medium or Low;
   - the check that found it, if a tool did.
3. **Closing line.** State that no files were changed, and that each proposed fix needs review
   before it is applied.

If `actionlint` or `zizmor` could not run, say so, give the reason, and state which coverage that
removes. `zizmor` without `GH_TOKEN` skips the audits that need the API.

## Sources

- GitHub, [awesome-copilot `github-actions-hardening`][hardening], for the review procedure, the
  severity scale and the report format, adapted here.
- GitHub, [Events that trigger workflows][events]
- GitHub, [Workflow syntax: `permissions`][permissions]

[events]:
  https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
[pull-request-target]:
  https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request_target
[workflow-run]:
  https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run
[permissions]:
  https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions
[hardening]:
  https://github.com/github/awesome-copilot/tree/df566343b3a685e821f8ebe8ea70a2a8eb8b857b/skills/github-actions-hardening
