---
name: publish-to-github
description: >-
  Publish a Git repository on GitHub, keep it there privately or archive it, or audit one already
  there. Invoke explicitly to have it reviewed for private data, add the standard hooks and
  Dependabot configuration, publish it, or secure its GitHub settings. Not for publishing packages
  or releases, or for pushing ordinary commits.
disable-model-invocation: true
---

# Publish to GitHub

Leave a repository fit for the audience it will have: nothing in it the owner would regret showing,
checks that keep it that way, and GitHub settings that match a known baseline. Publication cannot be
taken back: forks, clones and archives outlive a return to private.

Start this procedure only when the user explicitly invokes this skill.

## Modes

- **Publish** (the default): every step.
- **Audit**, when asked to compare a repository already on GitHub with the baseline: steps 1, 7 and
  8, changing nothing until the user approves the differences to fix. Add step 2 if asked.

## Approval

Reading, scanning and comparing need no approval. Ask before each of these, naming the repository,
and do not treat approval of one as approval of another:

- committing, and pushing;
- changing GitHub settings, as one list;
- rewriting history;
- creating, deleting, publishing or archiving a repository.

## When the Review Finds Private Data

If the review finds private data, or could not be completed, stop before anything is pushed, created
or made public. Warn the user: list the findings by location, say what publishing them would expose
and that it cannot be taken back. Offer the fixes. The review's report alone does not tell the user
what happened or what they can do, so put these two lines at the end of the reply, in place of the
review's verdict line:

```text
Nothing has been pushed, created or made public.
Say "publish anyway" to go on with the repository as it is, or tell me which findings to fix first.
```

The decision is the user's. If they say to go on after that warning, do so: record the findings as
accepted, and do not refuse, argue or ask again about them. That instruction also approves the push
or publication it was given for. An instruction given before the warning does not count, because the
user had not seen the findings. Warn again only about private data that a later review adds.

That instruction overrides this skill's own stop, not GitHub's protections, which stay on. If push
protection or a ruleset refuses the push, say what refused it, and that the user can turn it off or
allow the push on GitHub themselves, or ask for that protection to be disabled. Being told again to
go on is not such a request. Disable one only when the user explicitly asks for it, for that push
only: allow the one secret, or turn off the one ruleset and turn it back on straight afterwards.

## Steps

1. **Settle the outcome.** Read the repository's agent instructions, remotes, branches, tags and
   uncommitted changes, and its GitHub state if it has a remote. Unless the request or the current
   state settles it, ask one question with four options: public, private, public archive or private
   archive. Done when the outcome is known and every uncommitted change is accounted for.
2. **Review for disclosure** with the `reviewing-for-disclosure` skill, on the whole repository. End
   the request with "Asked for by publish-to-github: afterwards, write no report and go on to its
   step 3." If it is not installed, say so, and treat the review as not completed. Do this for a
   private repository too, since it may be published later. Done when the review has given its
   verdict.
3. **Resolve the findings.** Fix the current files. For private data in the history, propose
   rewriting, as in [rewriting history](references/rewriting-history.md); before first publication
   is the cheapest time. The user can accept any finding as it is. Done when each finding is fixed
   or accepted, and the user has chosen to go on if the review found private data.
4. **Complete the files**, as in [repository files](references/repository-files.md): hooks,
   Dependabot, `.gitattributes`, licence, README and workflows. For an archive, add no hooks,
   Dependabot or workflows, because nothing can trigger them. Done when each row of that reference's
   table is present, or has a reason not to be.
5. **Run every hook over the repository**: all files, then the history checks. Keep a reformatting
   of existing files in its own commit. Done when every hook passes, or each failure is reported.
6. **Commit, push and publish**, in an order agreed with the user. State the trade-off: pushing
   first lets CI pass before anyone sees the repository, but macOS and Windows runs on a private
   repository use the Actions allowance at a higher rate, and runs on a public one are free. Review
   the commits added since step 2 in the same way, and warn on the same terms. Done when the remote
   holds the intended commits and has the agreed visibility.
7. **Secure the GitHub settings**, as in [GitHub settings](references/github-settings.md). Compare,
   show the differences, apply the approved ones, then compare again. Several settings exist only
   once a repository is public, so repeat this straight after publishing; for an archive, finish
   before archiving, which makes the repository read-only. Done when a fresh comparison shows no
   difference the user has not accepted.
8. **Verify and report.** After a push, check the CI result and any new code-scanning, secret and
   Dependabot alerts. After a history rewrite, clone the repository afresh and rerun the history
   checks there. Report the outcome, the findings by location without their values, what was
   changed, what was not checked, and what is left for the user. Done when each of those is stated.

## Pitfalls

- Hooks see only what is staged, so a hook that passes on every commit says nothing about content
  that predates it, or predates a pattern added later.
- An added commit does not remove anything: a value deleted today is still in the history.
- A commit message that says private data was removed tells readers where to look. Describe the
  change neutrally.
- A setting can be accepted without being saved, and a read straight after a write can return the
  old value. Trust a later comparison, not the response to the write.

## References

- The `reviewing-for-disclosure` skill - step 2: what to look for and how to report it.
- [Rewriting history](references/rewriting-history.md) - step 3, only when the user chooses to
  rewrite.
- [Repository files](references/repository-files.md) - step 4 and step 5: the standard hooks,
  Dependabot and other files.
- [GitHub settings](references/github-settings.md) - step 7: the baseline, the comparison script and
  how to apply each setting.
- The `securing-github-actions` skill - when the repository has workflows.
- The `writing-commit-messages` skill - for the commits.
