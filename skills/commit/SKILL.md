---
name: commit
description: >-
  Commit local changes in Git, with unrelated changes in separate commits and each message in the
  collection's shape. Invoke explicitly to commit what is staged, or the work in progress. Not for
  only drafting a message, or for pushing.
disable-model-invocation: true
---

# Commit

Record the changes as commits that each do one thing and say why.

Start this procedure only when the user explicitly invokes this skill. Invoking it approves new
commits on the current branch, and nothing else: not a push, a new branch, or a change to an
existing commit. Amend one only when the user asks, and if a remote already has it, say first that
replacing it there needs a force-push.

## Steps

1. **Read the state.** Run `git status`, read the staged and unstaged differences and the relevant
   untracked files, and read what the repository's agent instructions say about commits. If `HEAD`
   is detached, or a merge, rebase, cherry-pick or revert is in progress, say so and ask how to go
   on. Done when you have read every change that could be committed, or told the user there is none.
2. **Choose the changes.**
   - Take what the user named. Otherwise, if anything is staged, take exactly that, because it is
     the user's selection. Otherwise take all the changes that belong to the work.
   - Leave out what does not belong in the history: a credential, local settings, build output,
     scratch files and debugging left in by mistake. Name each one you leave out. If the user staged
     it, ask before leaving it out. If they still want it in, commit it.

   Done when every changed file is either chosen or named as left out.

3. **Group them.** Put unrelated changes in separate commits, in an order in which each one works
   without the later ones. Keep a change with its tests and documentation. Split what the user
   staged only after asking, since that changes their selection. Done when each commit's changes can
   be described by one subject line.
4. **Commit each group.**
   - Stage it by path, not with `git add -A` or `git commit -a`. Where one file has changes for two
     groups, stage the part with `git apply --cached`, because `git add -p` needs a terminal.
   - Check that `git diff --cached` holds the group and nothing else.
   - Write the message with the `writing-commit-messages` skill. If it is not installed, follow the
     repository's instructions and the style of its recent commits.
   - Leave out any line that names an agent or model as author, co-author or generator, even if your
     own defaults add one, unless the repository's instructions or the user ask for it.
   - Pass the message in a file outside the repository, with `git commit -F FILE`, so that the shell
     changes nothing in it.

   If the commit is refused, follow [When a hook refuses](#when-a-hook-refuses). Done when
   `git log -1 --stat` shows the intended files and message.

5. **Report** each commit's ID and subject, what was left uncommitted and why, and any hook that
   changed a file. Do not push; the user can invoke `/push`.

## When a Hook Refuses

Nothing was committed, so correct the cause and commit again; do not amend, which would change the
commit before it.

- **It reformatted files**: check what it changed, stage those files again and retry. If a file also
  has changes left out of this commit, stage only the part that belongs.
- **It found a fault in these changes**: fix it if the fix is small and clear, and say so in the
  report. Otherwise give the user the output and stop.
- **It found a fault that was there before, or the hook itself fails**: give the user the output and
  stop.
- **Signing fails**: say so and stop, leaving signing on. It can need the user to unlock a key.

Keep the hooks on. Use `--no-verify` only when the user, having seen the failure, explicitly asks to
skip the hook, and for that commit only.

## References

- The `writing-commit-messages` skill - step 4: the shape and content of each message.
- The `push` skill - only when the user invokes it after the commits.
