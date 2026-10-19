---
ownership: authored
---

# Review checklist

Manual checks for a skill review, after `review_skill.sh` and the collection rules in `SKILL.md`.
The script's heuristic scans find candidates for some of these; none of them is settled by the
script alone.

## PII and private data

- Real names, email addresses, or Atlassian `accountId` values.
- Hardcoded ticket keys with real numbers (replace with `PROJ-XXXX` or `<KEY>`).
- Long numeric IDs that appear to be internal identifiers.
- Internal-only URL paths or identifiers that should stay private.

## Secrets and credentials

- API tokens, passwords, keys, or secrets.
- URLs containing credentials or session tokens.
- Embedded environment variable values.

## Reputational and content quality

- Internal codenames or unreleased names.
- Disparaging or embarrassing wording.
- Pompous or jargon-heavy prose; require straightforward factual language.
- Duplicate `SKILL.md` and `README.md` content without a clear purpose split.
- Wrong or unverified install commands.
