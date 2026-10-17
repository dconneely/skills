---
ownership: authored
---

# Commit message examples

Use these original synthetic examples when the change does not fit a simple subject line. Follow
repository conventions first and inspect the actual diff; none of these examples authorises staging
files, committing or changing repository policy.

## No issue identifier

Do not fabricate an issue or insert an empty scope:

```text
fix: preserve filters when advancing to the next page

- Keep the selected filters in the pagination request.
```

If the repository uses component scopes, derive one from its conventions and the actual change:

```text
fix(search): preserve filters when advancing to the next page
```

Conventional Commits permits optional scopes; it does not require issue identifiers or restrict
scopes to particular change types. The skill's fallback message shape is a local preference.

## Breaking change

Suppose a supported configuration key is removed without backward compatibility:

```text
feat!: remove the legacy cache configuration key

BREAKING CHANGE: Replace cache_timeout with cache.ttl in configuration.
```

Explain the real incompatibility and migration. Use `!` or the `BREAKING CHANGE:` footer according
to [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) and repository rules. Do
not label internal refactoring as breaking unless it changes a supported contract.

## Related and unrelated changes

A fix, its regression test and documentation of the corrected behaviour can form one logical commit.
Describe the fix's intent rather than list each file:

```text
fix: reject invalid ranges before writing export output

- Validate both bounds before opening the output file.
- Leave existing output unchanged when validation fails.
```

If the diff also contains an unrelated colour-theme update, recommend separate commits. Draft one
message per logical group if requested, but do not rearrange the index without permission. If the
user requires one message, describe the dominant intent and disclose the additional change rather
than pretending it is part of the fix.

## Evidence and issue references

Only state a reason, performance result or compatibility guarantee when supported by the diff and
available evidence. A faster-looking implementation does not establish a measured improvement.

Use an issue scope or footer only when its relationship to the changes is established. Follow the
repository's issue-reference syntax, and distinguish a reference from a closing instruction.
Mentioning an issue does not by itself establish that the commit resolves it.
