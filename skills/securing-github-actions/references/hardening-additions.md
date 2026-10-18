---
ownership: authored
---

# Hardening Additions

Read the section that applies. These rules extend the other references; they do not replace them.

## Contents

- Checkout refuses fork code on privileged triggers
- The job is the boundary for secrets
- Bot and actor conditions
- Dependabot running code
- Conditions that are always true
- Action references beyond pinning
- Other places untrusted text lands
- Checked-out code runs through more than `run:`
- Settings outside the YAML
- Secret scanning

## Checkout Refuses Fork Code on Privileged Triggers

From `actions/checkout` v7, checkout refuses fork pull request code in `pull_request_target`
workflows, and in `workflow_run` workflows that a pull request event started. It refuses when
`repository:` resolves to the fork, or `ref:` names or resolves to the pull request's head or merge
commit. The refusal was backported to the floating `v2` to `v6` major tags on 20 July 2026.

- Never add `allow-unsafe-pr-checkout`, the input that turns the refusal off. Its presence in a
  workflow is a finding to report, at the severity of the checkout it allows.
- Treat the refusal as a backstop, not the control. It does not cover a `run:` step that fetches the
  pull request with `git fetch` or `gh pr checkout`, events such as `issue_comment`, or a checkout
  pinned to a SHA, minor, or patch version of an older release. The rules in
  [untrusted-input.md](untrusted-input.md) still apply.
- Pin `actions/checkout` to a v7 release, so the refusal applies whatever the trigger.

## The Job Is the Boundary for Secrets

Any code that runs in a job can read every secret that job references, from the runner's process
memory, whichever step the secret was passed to. The tj-actions/changed-files compromise
(CVE-2025-30066, March 2025) read secrets this way.

- Passing a secret at step level keeps it out of other steps' environments, which prevents
  accidents. It does not protect the secret from a compromised action or dependency elsewhere in the
  same job.
- Put a step that holds a secret in its own job, separate from steps that run third-party tools,
  untrusted code, or a large dependency tree.
- Never load the whole `secrets` context, for example with `toJSON(secrets)`. Reference each secret
  by name. `zizmor` reports this as `overprovisioned-secrets`.
- Prefer environment secrets for deploy and release credentials, so an environment's protection
  rules gate them. `zizmor` reports secrets used in a job without an environment as
  `secrets-outside-env`.

## Bot and Actor Conditions

`github.actor` is whoever caused the latest event, which on a pull request is not necessarily its
author, and an attacker can arrange for a bot account to be the actor of an event on a pull request
they control. A condition such as `if: github.actor == 'dependabot[bot]'` is therefore not an
identity check. `zizmor` reports it as `bot-conditions`.

- Check the pull request's author as well: `github.event.pull_request.user.login`.
- A workflow that approves or merges pull requests automatically decides on that author and on what
  the update changes, never on the actor, a title, or a branch name. Keep its token to the scopes
  the merge needs.

## Dependabot Running Code

`insecure-external-code-execution: allow` in `.github/dependabot.yml` lets Dependabot run code from
the manifest during updates, for `bundler`, `mix`, and `pip`. GitHub's documentation warns that this
"could allow a compromised package to steal credentials or gain access to configured registries".

- Do not set it. If an update fails without it, update that dependency by hand instead.
- `zizmor` reports it as `dependabot-execution`.

## Conditions That Are Always True

An `if:` value with any text outside a single `${{ }}` is a non-empty string, and a non-empty string
is true. These are always true:

```yaml
if: |
  ${{ github.event_name == 'push' }}
if: ${{ github.event_name == 'push' }} && ${{ github.ref_name == 'main' }}
```

Write the condition without `${{ }}`, as
`if: github.event_name == 'push' && github.ref_name == 'main'`, or use a block scalar without a
trailing newline, `|-` or `>-`.

`contains()` with a string as its first argument matches any substring, so
`contains('refs/heads/main refs/heads/develop', github.ref)` is also true for `refs/heads/mai`. Pass
a real list, `contains(fromJSON('["refs/heads/main", "refs/heads/develop"]'), github.ref)`, or
compare each value with `==`.

An always-true condition on an authorisation gate opens the gate. `actionlint` reports the first
case as `if-cond`; `zizmor` reports them as `unsound-condition` and `unsound-contains`.

## Action References Beyond Pinning

A SHA pin fixes what runs, not whether it should. Also check:

- **Archived actions.** An archived repository receives no security fixes. Replace the action.
  `zizmor` reports it as `archived-uses`.
- **Version comments.** The comment must name the release whose tag points at the pinned commit, and
  the commit must be one a release tag points at. `zizmor` reports a mismatch as
  `ref-version-mismatch`, and a SHA that no tag points at as `stale-action-refs`.
- **Ambiguous refs.** A name that is both a branch and a tag in the action's repository can resolve
  to either. Pin by SHA. `zizmor` reports it as `ref-confusion`.
- **Renamed or moved repositories.** A `uses:` that only works through GitHub's redirect from an old
  owner or name depends on nobody re-registering that name. Use the current owner and name.
- **Unnecessary actions.** Where a tool already installed on the runner image does the job, such as
  `gh` or `jq`, use it in a `run:` step rather than adding a dependency. `zizmor` reports these as
  `superfluous-actions`.

## Other Places Untrusted Text Lands

- **Job summaries.** `$GITHUB_STEP_SUMMARY` renders GitHub Flavored Markdown on the run page.
  Untrusted text written there can add links and images that look like part of the run. Write it
  inside a code block, and pass it through `env:` like any other untrusted value.
- **Log lines.** The runner reads a log line that starts with `::` as a workflow command. Printing
  untrusted content, such as a pull request body or a file from the pull request, can therefore
  issue commands such as `::add-mask::` or `::error::`. Wrap such output in
  `::stop-commands::<token>` and `::<token>::`, with a token generated at random for each run.
- **Insecure commands.** Setting `ACTIONS_ALLOW_UNSECURE_COMMANDS` re-enables the `set-env` and
  `add-path` workflow commands, which let any printed line set the environment or `PATH`. Never set
  it; use the environment files instead. `zizmor` reports it as `insecure-commands`.

## Checked-Out Code Runs Through More Than `run:`

After a checkout, much of what a job does reads the working tree. In a privileged job, checking out
untrusted code runs that code even if no `run:` step names it:

- `uses: ./.github/actions/...` runs the version of the local action in the checkout, which is the
  pull request's version.
- Package managers, build tools, test runners, and linters read their configuration and plugins from
  the working tree.
- An AI coding agent reads instruction files such as `CLAUDE.md` and `AGENTS.md` from the working
  tree. See [agentic-workflows.md](agentic-workflows.md).

## Settings Outside the YAML

Some controls are repository or organisation settings, which neither `actionlint` nor `zizmor` can
see. A review states which of them it checked:

- **Workflow permissions**: read access only, the restricted setting, so that a workflow without a
  `permissions:` block gets the least.
- **Allow GitHub Actions to create and approve pull requests**: off, unless a workflow needs it. A
  workflow that can approve pull requests can satisfy a required review.
- **Require actions to be pinned to a full-length commit SHA**: on.
- **Fork pull request workflows**, for private repositories: leave **Send write tokens to workflows
  from pull requests** and **Send secrets to workflows from pull requests** off.
- **Require approval for fork pull request workflows**: see
  [untrusted-input.md](untrusted-input.md).

With admin read access, `gh api repos/OWNER/REPO/actions/permissions/workflow` returns the first two
as `default_workflow_permissions` and `can_approve_pull_request_reviews`, and
`gh api repos/OWNER/REPO/actions/permissions` returns the third as `sha_pinning_required`.

## Secret Scanning

Workflow files, action definitions, `dependabot.yml` registry blocks, and the scripts they call are
common places for a token or password to be pasted in while debugging.

- Never write a credential into these files. Use a secret, or a variable for a value that is not
  secret. `zizmor` reports registry credentials written into a workflow as
  `hardcoded-container-credentials`.
- Turn on secret scanning and push protection for the repository. Push protection for a repository
  is off by default.
- Where the repository already runs a secret scanner such as Gitleaks, in a pre-commit hook or a
  workflow, run it over the change. Do not add one to the repository's configuration without asking.
- If a secret has been committed, revoke or rotate it first. Removing it from the history does not
  remove it from clones, forks, or caches that already have it.

## Sources

- GitHub, [Safer `pull_request_target` defaults for `actions/checkout`][checkout-changelog], and
  [`actions/checkout` v7.0.0][checkout-v7]
- GitHub, [Dependency caching: restrictions for accessing a cache][caching]
- GitHub, [Dependabot options reference][dependabot]
- GitHub, [Workflow commands][workflow-commands]
- GitHub, [Managing GitHub Actions settings for a repository][settings]
- GitHub, [About secret scanning][secret-scanning] and [About push protection][push-protection]
- GitHub, [Removing sensitive data from a repository][sensitive-data]
- zizmor, [Audit rules][zizmor-audits]
- rhysd, [actionlint checks: `if:` conditions][actionlint-if]

[checkout-changelog]:
  https://github.blog/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/
[checkout-v7]: https://github.com/actions/checkout/releases/tag/v7.0.0
[caching]: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
[dependabot]:
  https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference
[workflow-commands]:
  https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
[settings]:
  https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository
[secret-scanning]:
  https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning
[push-protection]:
  https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection
[sensitive-data]:
  https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
[zizmor-audits]: https://docs.zizmor.sh/audits/
[actionlint-if]: https://github.com/rhysd/actionlint/blob/main/docs/checks.md
