---
name: push
description: >-
  Push the current Git branch after a review of the commits about to leave for private data, then
  check CI and new alerts. Invoke explicitly to push ordinary commits to a remote that already
  exists. Not for committing, opening a pull request, or publishing a repository for the first time.
disable-model-invocation: true
---

# Push

Send the current branch to its remote with nothing in it that the owner would regret showing, and
find out whether it worked there. A pushed commit cannot be taken back: a clone, a fork or a cached
page can keep it after a later rewrite.

Start this procedure only when the user explicitly invokes this skill. Invoking it approves an
ordinary push of the current branch, and nothing else: not a commit, a tag, another branch, a
force-push, a pull request or a change to a setting.

## Steps

1. **Find what would leave.**
   - Take the destination from the request, otherwise from where the branch already pushes
     (`git rev-parse --abbrev-ref '@{push}'`), otherwise from the only remote, under the same branch
     name. If that leaves a choice, or `HEAD` is detached, ask. If there is no remote, stop and
     suggest `/publish-to-github`.
   - Run `git fetch REMOTE`, then list the commits the destination does not have:
     `git log --oneline HEAD --not --remotes=REMOTE`. Name the remote, because a commit that only a
     private remote has is still new to a public one.
   - If the destination has commits that this branch does not, stop and follow
     [When the branches have diverged](#when-the-branches-have-diverged).

   Done when you can state the destination, its visibility if known, the commits and the commit ID
   at `HEAD`, or have told the user that there is nothing to push. Say if uncommitted changes are
   being left behind.

2. **Review those commits** with the `reviewing-for-disclosure` skill. Give it that range, and end
   the request with "Asked for by push: afterwards, write no report and go on to its step 3." Have
   it review the whole repository instead when the remote has no commits yet. If the skill is not
   installed, say so and treat the review as incomplete. Done when the review has given its verdict.
3. **Act on the verdict.**
   - `no private data found`, with no judgement findings: go on.
   - `no private data found`, with judgement findings: if the destination is public, or you cannot
     tell, list them and ask once, ending the reply as in
     [When the review finds private data](#when-the-review-finds-private-data). Otherwise go on, and
     keep them for the report.
   - `private data found` or `incomplete`: follow
     [When the review finds private data](#when-the-review-finds-private-data).

   Done when nothing found needs an answer, or the user has said to go on.

4. **Push the commit that was reviewed**, by its ID, so that nothing added since goes with it:
   `git push --no-follow-tags REMOTE COMMIT_ID:refs/heads/BRANCH`. If the branch has no upstream,
   set it afterwards with `git branch --set-upstream-to=REMOTE/BRANCH`. If a hook refuses the push,
   report what it found and leave the hook on. Done when the remote branch is at that commit.
5. **Check the result**, on GitHub with `gh`:
   - CI: find the runs for that commit (`gh run list --commit COMMIT_ID`), which can take a few
     seconds to appear, and wait for them to finish, in the background if you can. For a failure,
     read the log and give the cause. A job cancelled because no runner was free is not a fault in
     the commits; offer to run it again.
   - Alerts: list the open code-scanning, secret-scanning and Dependabot alerts, and pick out those
     created since the push.

   Done when every run has finished and each new alert is listed, or you have said which could not
   be checked and why, such as a remote that is not GitHub or a repository without Actions.

6. **Report** the destination, the commits pushed, the review's judgement findings by location, the
   CI result, new alerts and what was not checked. Propose a fix for a failure rather than pushing
   one, since another push needs its own review.

## When the Review Finds Private Data

Push nothing. Warn the user: list the findings by location, say what the push would expose and to
whom, and say that nothing has been pushed. If the review is incomplete, say what was not read.
Offer the fixes. Changing the unpushed commits is a rewrite, so make that fix only when the user
chooses it, then start again from step 1. A new commit that deletes the value does not fix it,
because the earlier commit is pushed too.

The review's report alone does not tell the user what happened or what they can do. Put these two
lines at the end of the reply, in place of the review's verdict line:

```text
Nothing has been pushed to DESTINATION, which is VISIBILITY.
Say "push anyway" to push these commits as they are, or tell me which findings to fix first.
```

The decision is the user's. If they say to go on after that warning, push: do not refuse, argue or
ask again. An instruction given before the warning does not count, because the user had not seen the
findings.

That instruction overrides this skill's own stop, not the protections on GitHub, which stay on. If
push protection or a ruleset refuses the push, say what refused it, and that the user can turn it
off or allow the push on GitHub themselves, or ask for that protection to be disabled. Being told
again to go on is not such a request. Disable one only when the user explicitly asks for it, for
that push only: allow the one secret, or turn off the one ruleset and turn it back on straight
afterwards.

## When the Branches Have Diverged

Say how many commits each side has that the other does not, and offer the choices: rebase onto the
remote branch, merge it, or replace it. Do the one the user chooses, then start again from step 1.

Replacing it is a force-push, which can destroy other people's commits. List the commits that the
remote branch would lose, and ask for approval of that alone; going on after a disclosure warning
does not cover it. Then use `--force-with-lease=BRANCH:REMOTE_COMMIT_ID`, with the ID whose commits
you listed, so that the push fails if someone has pushed since.

## References

- The `reviewing-for-disclosure` skill - step 2: what to look for, and the verdict.
- The `publish-to-github` skill - a repository without a remote, or one about to become public.
