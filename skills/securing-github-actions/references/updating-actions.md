---
ownership: authored
---

# Updating Actions

Read this when asked to update, bump or refresh a repository's pinned actions and reusable
workflows, to fix Dependabot alerts on them, or whether any are due for update, without another
change to the workflows. The pinning rules are in [supply-chain.md](supply-chain.md), and the
commands in the skill's "Resolving a SHA" section; this file is the procedure around them.

## Steps

1. Read open alerts when the request concerns them: `gh api repos/OWNER/REPO/dependabot/alerts`,
   keeping those in the `github-actions` ecosystem. Done when each relevant alert has a fixed
   version, or is reported as not fixable by a version change.
2. List available updates without changing files, with pinact's check form, passing any `action.yml`
   paths as arguments. If pinact is not installed, ask the user before installing it, or resolve
   each reference with `gh api` as the skill describes. Done when every `uses:` reference has a
   current and a newest eligible version, and `git diff --stat .github` shows no change.
3. For each candidate, record its release date, and read the release notes of every version it
   skips. Done when each is recorded as apply, wait (with its eligible date), or ask for approval of
   a major change, a minor change or a pre-release that fixes a critical or high alert.
4. Before changing files, present two tables in the conversation. Every row in both shows the
   current version and the file that pins it.
   - **Proposed updates**: action or reusable workflow; proposed version; release date; expected
     effects, such as a changed runtime, input or default. Mark major and minor changes.
   - **Not being updated**: every reference with a later available version that is not proposed,
     with the later version and the reason, and the eligible date where the reason is the cooldown.

   Ask the user to confirm the exact set, and each major or minor change separately. Done when both
   tables account for every available update and the user has confirmed the exact set.

5. Apply the updates with pinact's write form when the confirmed set is every update it reports;
   otherwise change only the confirmed pins, resolving each SHA as the skill describes. Done when
   every changed pin corresponds to the confirmed set and carries its version comment.
6. Run the verify loop in [verifying.md](verifying.md). Done when it is clean or its bound is
   reached.
7. Report the changes, items waiting for the cooldown with their eligible dates, and alerts that
   remain open with the reason. Offer to commit the changes, using `writing-commit-messages` for the
   message where it is available. Commit only after the user agrees; leave pushing to the user.

## Version Rules

- **Cooldown**: propose the newest release published at least 7 days before today, or the
  repository's own cooldown where it sets one. A newer release goes under "Not being updated" with
  the date it becomes eligible.
- **A version the user asks for by name** inside the cooldown is approved by that request: state its
  release date, eligible date and known trade-offs, then include it, and update that pin by hand.
  The request waives only the cooldown; a major or minor change still needs its own approval.
- **Pre-releases**: skip them. When a pre-release is the only fix for a critical or high alert, ask
  about it as for a major or minor change.
- **Staying behind**: where a version must stay older, state the reason in a comment on the line, as
  [supply-chain.md](supply-chain.md) requires.
