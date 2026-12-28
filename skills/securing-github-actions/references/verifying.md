---
ownership: authored
adaptedFrom: https://github.com/konstruktoid/agent-instructions-skills/tree/15263453e17fbb3c887947c55a78292a996a3e78/skills/github/github-actions-security
license: Apache-2.0
copyright: "2016 Thomas Sjögren"
modified: "Moved from this skill's SKILL.md, itself modified from the source above; the changes are listed in ../LICENCE."
---

# Verifying a Change

Read this before declaring any workflow change done, and work through it to the checklist at the
end.

## Contents

- The checks, in order
- The bounded loop
- Verification checklist

## The Checks, in Order

Never declare a workflow change done from the edit alone. A workflow that parses is not a workflow
that is safe, and a workflow that is safe is not a workflow that runs.

The verifiers are held to the rule this skill applies to everything else: a verifier resolved from
`:latest` or a bare package name is a mutable dependency that decides whether a change passes. The
container is pinned by digest rather than by tag, because the tag is a mutable reference to whatever
image is published under it next, and the command below mounts the working tree into it; bump it
deliberately, to the newest release that clears the cooldown. `zizmor` instead resolves to the
newest release that is at least seven days old, the same cooldown as for actions, and no older than
a known minimum.

Run, in this order:

1. **`actionlint`**, over every workflow in the repository. It catches schema errors, invalid
   expressions, unknown runner labels, and ShellCheck findings inside `run:` blocks. Run it if it is
   installed. Otherwise run the container, which is v1.7.12. If Docker is needed and not running,
   ask the user to start it rather than working around it.

   ```sh
   docker run --rm -v "$PWD:/repo" -w /repo \
     rhysd/actionlint@sha256:b1934ee5f1c509618f2508e6eb47ee0d3520686341fec936f3b79331f9315667 \
     -color
   ```

   In Git Bash or another MSYS2 shell, prefix the command with `MSYS_NO_PATHCONV=1`. Otherwise the
   shell rewrites `/repo` into a Windows path and Docker rejects the working directory (verified on
   Windows).

2. **`zizmor`**, over workflows and action definitions. This is the security audit: template
   injection, unpinned actions, excessive permissions, credential persistence, artefact poisoning,
   and dangerous triggers. Run `zizmor --persona=pedantic .` directly if `zizmor` is installed and
   at least version `1.30.0`. Otherwise run it through `uvx`:

   ```sh
   uvx --exclude-newer "7 days" --from "zizmor>=1.30.0" zizmor --persona=pedantic .
   ```

   A duration for `--exclude-newer` needs a recent `uv`. If it rejects one, pass the date seven days
   ago in RFC 3339 form instead, such as `2026-01-01T00:00:00Z`. Report the `zizmor` version that
   ran, from `zizmor --version` in the same command form.

   Exit code 0 means no findings, and 11 through 14 mean findings by ascending severity. Codes 1
   through 3 mean the run itself failed, which is not a pass. Set `GH_TOKEN` to enable the audits
   that need the API, or accept the reduced offline coverage and say so. `--fix` applies mechanical
   fixes such as SHA pinning; review its diff rather than trusting it.

3. **The repository's own configured checks**, if it already runs a workflow linter, a YAML linter,
   or `pre-commit`. Run what is configured rather than a separately chosen parallel tool.

4. **The workflow itself**, when the change alters behaviour rather than only structure. Never run
   `git push`: ask the user to push the change to a branch, then read the run. For a
   `workflow_dispatch` workflow already on the remote, `gh workflow run` also works. Confirm the run
   passed and that no step logged a secret. A syntactically valid workflow that never ran is
   unverified.

   `gh workflow run` has effects outside the working copy: it triggers the workflow as it exists on
   the remote and spends whatever credentials that workflow's configuration grants the runner.
   Discarding local changes does not undo it. Ask before running it, naming the workflow, and wait
   for the answer, unless the host runtime already gates the command, in which case say which gate
   is relied on.

   Anything provable only on a runner is behavioural, not structural, so a change to it cannot skip
   this step as structural only. An egress allowlist entry and a runner device permission are both
   in this category. When a run cannot exercise the change, say plainly that it is unverified and
   name the event that would exercise it, such as a pull request that changes a dependency manifest
   for an allowlist entry reached only by that code path.

If the repository has no workflow linting configured, run these as one-off checks and report the
findings. Do not add a linter to the repository's configuration as part of an unrelated change.

## The Bounded Loop

One **attempt** is one full fix-and-rerun cycle: apply fixes for the findings from the previous run,
then rerun every check above to completion. Reading output, or re-reading a file without changing
anything, is not an attempt.

- Baseline the loop at 3 attempts.
- Continue past 3 only while making measurable progress, meaning each cycle ends with strictly fewer
  findings than the one before it.
- Stop early, before 3 attempts, if the loop is oscillating: the same findings recur, the count
  stops dropping, or a fix for one finding reintroduces another.
- When stopping for either reason, report to the user rather than proceeding or silently giving up.
  Name the failing check, include its output, and state what was tried.

Suppress a `zizmor` finding only in `zizmor.yml`, with a comment giving the reason. Never add a
suppression to reach a clean run.

## Verification Checklist

- [ ] Verify loop run to a clean result, or stopped under the rules above with unresolved issues
      reported, naming the failing check and its output
- [ ] `actionlint` clean
- [ ] `zizmor` clean, with no new suppression that lacks a stated reason
- [ ] The workflow ran successfully, or the change is structural only and this is stated. A change
      to an egress allowlist or to runner device permissions is behavioural: name it as unverified
      until a run exercises it, and say which event would exercise it
- [ ] `permissions: {}` at workflow level, with every job granting only the scopes its steps use
- [ ] Every third-party action pinned to a full commit SHA that was resolved, not recalled, with a
      version comment
- [ ] Each pinned version is the newest release that clears the cooldown, looked up during this
      change, or the reason for staying further behind is stated
- [ ] No `${{ }}` interpolation of event data inside a `run:` block, a `script:` block, or a shell
      argument
- [ ] No untrusted data written to `$GITHUB_ENV`, `$GITHUB_OUTPUT`, or `$GITHUB_PATH`, and any
      multi-line value the workflow writes there uses a random delimiter
- [ ] `actions/checkout` uses `persist-credentials: false`, or the job's need for the credential is
      stated
- [ ] Every job sets `timeout-minutes`
- [ ] No `pull_request_target` or `workflow_run` job checks out or executes fork-controlled code
- [ ] No secret reaches a job that runs untrusted code, and no `secrets: inherit`
- [ ] No `allow-unsafe-pr-checkout`, and `actions/checkout` pinned to a v7 release
- [ ] No job that holds a secret also runs third-party tools or untrusted code it does not need, and
      no `toJSON(secrets)`
- [ ] No `if:` condition that is always true, and no identity check on `github.actor` alone
- [ ] No `insecure-external-code-execution` in `dependabot.yml`
- [ ] No credential written into a workflow, action, `dependabot.yml`, or script
- [ ] No self-hosted runner in a public repository
- [ ] Cloud access uses OIDC with an exact-match trust condition, or the reason for a static
      credential is stated
- [ ] No user or system information published: no environment dumps or `set -x`, and no runner path,
      hostname, or account name left in logs, artefacts, or output a step commits back
- [ ] Every reference file matched in the triage list in SKILL.md was read and applied
