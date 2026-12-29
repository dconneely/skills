---
ownership: authored
---

# Rewriting history

Read this only when the user chooses to remove something from the history. A rewrite changes the ID
of every commit from the first affected one onwards.

## Before

1. Revoke any exposed credential. Done when the provider no longer accepts it.
2. Check what depends on the old commit IDs: pins in other repositories, submodules, tags, open pull
   requests, other clones and links in the documentation. Done when each is listed for the user.
3. Make a backup outside the repository with `git bundle create <file> --all`, and record its path.
   Done when `git bundle verify <file>` passes.

## Rewrite

Work in a fresh clone with [`git filter-repo`](https://github.com/newren/git-filter-repo):
`--replace-text` for file contents, `--replace-message` for commit messages, `--invert-paths --path`
for whole files, and `--mailmap` for identities. Keep the replacement file outside the repository,
since it lists the values being removed.

- It removes the `origin` remote; add it back.
- It strips commit signatures. Sign the commits again if the old ones were signed, keeping each
  author and committer date.
- A replacement can also change code or a decision record. Compare the final tree with the original,
  and expect only the intended differences.

Done when the history checks in [disclosure review](disclosure-review.md) pass on the rewritten
clone, the tree differs only as intended, and the build and tests pass.

## Replace the remote

**Never pushed:** there is nothing to replace.

**Already pushed:** a force-push is not enough. GitHub still serves the old commits by ID, and keeps
them through pull requests, forks and Actions runs. For a repository without forks or history worth
keeping there, the reliable fix is to delete it and create it again:

1. Save what a clone does not hold: the settings (run the comparison script in
   [GitHub settings](github-settings.md)), description, topics, labels, issues, releases and their
   assets, Actions secret names and variables, webhooks and deploy keys. Issues, pull requests,
   stars and secret values cannot be carried over. Done when the user has seen what will be lost.
2. Ask the user to approve deleting that repository by name. Deleting needs the `delete_repo` scope;
   prefer that the user does it in the browser.
3. Create it again as private, push, and reapply the settings. Done when a fresh clone passes the
   history checks.

Where the repository must be kept, turn off the rulesets on the default branch and release tags for
that push only, force-push, turn them back on, and ask GitHub Support to remove the cached commits.

## After

- Replace every other clone, on every machine, with a fresh one: pulling into an old clone merges
  the removed commits back.
- Update the pins and links listed earlier.
- Tell the user where the backup is and that it still contains what was removed, so that they can
  delete it once satisfied.
