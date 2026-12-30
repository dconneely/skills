---
name: prepare-for-publication
description: >-
  Prepare a Git repository to be published on GitHub, kept there privately or archived, or audit one
  already there. Invoke explicitly to check its files, history and metadata for private or
  regrettable content, add the standard hooks and Dependabot configuration, or secure its GitHub
  settings. Not for publishing packages or releases, or for reviewing a single commit.
disable-model-invocation: true
---

# Prepare for Publication

Leave a repository fit for the audience it will have: nothing in it the owner would regret showing,
checks that keep it that way, and GitHub settings that match a known baseline. Publication cannot be
taken back: forks, clones and archives outlive a return to private.

Start this procedure only when the user explicitly invokes this skill.

## Modes

- **Prepare** (the default): every step.
- **Review only**, when asked just to check for private data or whether a repository is safe to
  publish: steps 1, 2 and 8. Change nothing.
- **Audit**, when asked to compare a repository already on GitHub with the baseline: steps 1, 7 and
  8, changing nothing until the user approves the differences to fix. Add step 2 if asked.

## Approval

Reading, scanning and comparing need no approval. Ask before each of these, naming the repository,
and do not treat approval of one as approval of another:

- committing, and pushing;
- changing GitHub settings, as one list;
- rewriting history;
- creating, deleting, publishing or archiving a repository.

## Steps

1. **Settle the outcome.** Read the repository's agent instructions, remotes, branches, tags and
   uncommitted changes, and its GitHub state if it has a remote. Unless the request or the current
   state settles it, ask one question with four options: public, private, public archive or private
   archive. Done when the outcome is known and every uncommitted change is accounted for.
2. **Review for disclosure**, as in [disclosure review](references/disclosure-review.md): files,
   history, commit metadata and what GitHub already holds. Do this for a private repository too,
   since it may be published later. Done when every area in that reference is reported as checked,
   with its findings, or as not checked, with the reason.
3. **Resolve the findings.** Fix the current files. Where a finding is in the history, let the user
   choose between accepting it and rewriting, as in
   [rewriting history](references/rewriting-history.md); before first publication is the cheapest
   time to rewrite. Done when each finding is fixed, or accepted by the user.
4. **Complete the files**, as in [repository files](references/repository-files.md): hooks,
   Dependabot, `.gitattributes`, licence, README and workflows. For an archive, add no hooks,
   Dependabot or workflows, because nothing can trigger them. Done when each row of that reference's
   table is present, or has a reason not to be.
5. **Run every hook over the repository**: all files, then the history checks. Keep a reformatting
   of existing files in its own commit. Done when every hook passes, or each failure is reported.
6. **Commit, push and publish**, in an order agreed with the user. State the trade-off: pushing
   first lets CI pass before anyone sees the repository, but macOS and Windows runs on a private
   repository use the Actions allowance at a higher rate, and runs on a public one are free. Repeat
   step 2 for anything added since. Done when the remote holds the intended commits and has the
   agreed visibility.
7. **Secure the GitHub settings**, as in [GitHub settings](references/github-settings.md). Compare,
   show the differences, apply the approved ones, then compare again. Several settings exist only
   once a repository is public, so repeat this straight after publishing; for an archive, finish
   before archiving, which makes the repository read-only. Done when a fresh comparison shows no
   difference the user has not accepted.
8. **Verify and report.** After a push, check the CI result and any new code-scanning, secret and
   Dependabot alerts. After a history rewrite, clone the repository afresh and rerun the history
   checks there. Report the outcome, the findings by location without their values, what was
   changed, what was not checked, and what is left for the user. Done when each of those is stated.

## Gotchas

- Hooks see only what is staged, so a hook that passes on every commit says nothing about content
  that predates it, or predates a pattern added later.
- An added commit does not remove anything: a value deleted today is still in the history.
- A commit message that says private data was removed tells readers where to look. Describe the
  change neutrally.
- A setting can be accepted without being saved, and a read straight after a write can return the
  old value. Trust a later comparison, not the response to the write.

## References

- [Disclosure review](references/disclosure-review.md) - step 2: what to look for and how to report
  it.
- [Rewriting history](references/rewriting-history.md) - step 3, only when the user chooses to
  rewrite.
- [Repository files](references/repository-files.md) - step 4 and step 5: the standard hooks,
  Dependabot and other files.
- [GitHub settings](references/github-settings.md) - step 7: the baseline, the comparison script and
  how to apply each setting.
- The `securing-github-actions` skill - when the repository has workflows.
- The `writing-commit-messages` skill - for the commits.
