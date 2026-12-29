---
ownership: authored
---

# GitHub settings

The baseline, how to compare a repository with it, and how to apply it. The comparison only reads;
every command under [Apply](#apply) changes the repository and needs the user's approval.

## Contents

- Compare
- Baseline
- Apply: features and merging, Actions, Dependabot, and what waits until it is public

## Compare

Run the script with Python 3.9 or later, signed in to `gh` as an administrator of the repository.
Resolve its path from this skill's directory:

```sh
python3 scripts/check_github_settings.py OWNER/REPO --outcome public
```

`--outcome` is `public`, `private`, `public-archive` or `private-archive`. Each line is one of:

- `ok` - matches the baseline;
- `differs` - does not match: apply it, or have the user accept it;
- `choice` - depends on the project, and is shown for information;
- `n/a` - GitHub does not offer it for this repository, such as rulesets on a private one;
- `unknown` - could not be read; the reason follows.

Exit codes: `0` nothing differs or is unknown, `1` something does, `2` a usage or access error. Use
`--format json` to keep a copy of the results, for example before recreating a repository. Its
regression tests are in `scripts/check_github_settings_tests.py`.

## Baseline

| Area                | Public and private                                                                                                              | Only offered when public                                                           |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Features            | description set; wiki, projects and discussions off                                                                             |                                                                                    |
| Merging             | squash and rebase allowed, merge commits off; merged branches deleted; branch updates always suggested                          | auto-merge allowed                                                                 |
| Actions             | off where there are no workflows; otherwise selected actions only, pinned to a SHA; logs and artefacts kept for at most 30 days | approval for every outside contributor's run                                       |
| Workflow token      | read-only; cannot approve pull requests                                                                                         |                                                                                    |
| Self-hosted runners | none on a public repository, where an outside pull request could run code on them; listed on a private one                      |                                                                                    |
| Pages               | where used: HTTPS enforced, and a custom domain verified, because an unverified one can be taken over                           |                                                                                    |
| Dependabot          | alerts and security updates on                                                                                                  |                                                                                    |
| Security            |                                                                                                                                 | secret scanning, push protection, private vulnerability reporting                  |
| Default branch      |                                                                                                                                 | ruleset against deletion and force-pushes, which nobody can bypass                 |
| Release tags        |                                                                                                                                 | ruleset on `v*` against deletion, moving and force-pushes, which nobody can bypass |
| Code scanning       |                                                                                                                                 | CodeQL default setup, where Actions is on                                          |
| Immutable releases  | off, because turning it off later does not release the tags it has already fixed                                                |                                                                                    |

An archive is minimal instead: Actions, issues, wiki, projects and discussions off, then archived
last. Dependabot and private vulnerability reporting are not offered for an archived repository. A
Pages site stays up, so its row still applies.

Both rulesets have to be turned off for a history rewrite that moves the default branch or a release
tag, and turned on again straight after it.

A paid plan offers some of the last column on private repositories too. The script reports what
GitHub returns.

**Project choices.** Settle these with the user where the project gives a reason:

- access: the script lists collaborators, invitations, deploy keys, webhooks and the names of
  secrets. Remove what is no longer needed, especially before publishing;
- issues, when outside reports are wanted;
- GitHub Releases, when there are files to download or people who watch for versions;
- required reviews or status checks, when others contribute.

## Apply

Apply only the approved differences. Replace `OWNER/REPO` in each. With `gh api`, `-F` sends `true`
and `false` as booleans and `-f` sends text.

```sh
# Features and merging
gh api -X PATCH repos/OWNER/REPO -f description='...' -F has_wiki=false -F has_projects=false \
  -F has_discussions=false -F allow_squash_merge=true -F allow_rebase_merge=true \
  -F allow_merge_commit=false -F delete_branch_on_merge=true -F allow_update_branch=true

# Actions: off, or restricted
gh api -X PUT repos/OWNER/REPO/actions/permissions -F enabled=false
gh api -X PUT repos/OWNER/REPO/actions/permissions -F enabled=true -f allowed_actions=selected \
  -F sha_pinning_required=true
gh api -X PUT repos/OWNER/REPO/actions/permissions/selected-actions \
  -F github_owned_allowed=true -F verified_allowed=true
gh api -X PUT repos/OWNER/REPO/actions/permissions/workflow \
  -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
gh api -X PUT repos/OWNER/REPO/actions/permissions/artifact-and-log-retention -F days=30

# Pages, where used; and a self-hosted runner to remove, by its ID
gh api -X PUT repos/OWNER/REPO/pages -F https_enforced=true
gh api -X DELETE repos/OWNER/REPO/actions/runners/RUNNER_ID

# Dependabot alerts, then security updates, which need them
gh api -X PUT repos/OWNER/REPO/vulnerability-alerts
gh api -X PUT repos/OWNER/REPO/automated-security-fixes

# Once public
gh api -X PATCH repos/OWNER/REPO -F allow_auto_merge=true
gh api -X PATCH repos/OWNER/REPO --input assets/secret-scanning.json
gh api -X PUT repos/OWNER/REPO/private-vulnerability-reporting
gh api -X PUT repos/OWNER/REPO/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=all_external_contributors
gh api -X POST repos/OWNER/REPO/rulesets --input assets/protect-default-branch.json
gh api -X POST repos/OWNER/REPO/rulesets --input assets/protect-release-tags.json
gh api -X PATCH repos/OWNER/REPO/code-scanning/default-setup -f state=configured
```

The files are [secret-scanning.json](../assets/secret-scanning.json),
[protect-default-branch.json](../assets/protect-default-branch.json) and
[protect-release-tags.json](../assets/protect-release-tags.json); resolve their paths from this
skill's directory.

- `selected-actions` replaces the whole list. Where a workflow uses an action that is neither
  GitHub's nor a verified creator's, add each as `-f 'patterns_allowed[]=OWNER/ACTION@*'`, or its
  runs fail.
- Check for a ruleset that already covers the default branch or the release tags before adding one.
- Verify a Pages domain in the browser, in the Pages settings of the account or organisation, not of
  the repository: GitHub documents no API for it.
- The script does not see runners or secrets shared by an organisation, or secrets of an
  environment.
- A new retention period applies only to runs after it, so older logs and artefacts keep theirs.
- Code scanning can flag deliberately flawed test fixtures. Report those alerts, and leave
  dismissing them to the user.

To publish, once approved:
`gh repo edit OWNER/REPO --visibility public --accept-visibility-change-consequences`. To archive,
last of all: `gh repo archive OWNER/REPO --yes`.
