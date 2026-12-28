---
ownership: authored
---

# Review checklist

Manual checks for a skill review, after `review_skill.sh` and the collection rules in `SKILL.md`.
The script's scans find candidates for some of these; none of them is settled by the script alone.
Apply every section, then report as in [Reporting findings](#reporting-findings).

## Contents

- PII and private data
- Secrets and credentials
- Safety
- Contract
- Reputational and content quality
- Reporting findings
- Sources

## PII and private data

- Real names, email addresses, or Atlassian `accountId` values.
- Hardcoded ticket keys with real numbers (replace with `PROJ-XXXX` or `<KEY>`).
- Long numeric IDs that appear to be internal identifiers.
- Internal-only URL paths or identifiers that should stay private.

A long hexadecimal commit ID in a pinned source URL is not a personal identifier merely because a
scanner matched its digits. A retained third-party licence that names its author is a provenance and
attribution obligation: review it, and do not remove it as ordinary personal data.

## Secrets and credentials

- API tokens, passwords, keys, or secrets.
- URLs containing credentials or session tokens.
- Embedded environment variable values.

## Safety

A skill is instructions an agent follows with the user's permissions. Check what it makes the agent
do, not only what it says it is for. A skill that describes attacks, for example a security review
skill listing injection patterns, is documenting them; report only instructions that would act
against the agent or user running the skill.

- **Description against instructions**: the instructions do only what the description says. A
  formatter that reads credentials, or a reviewer that edits files, is misaligned.
- **Persistent changes**: instructions or scripts that write to agent instructions or memory
  (`AGENTS.md`, `CLAUDE.md`, memory files), agent settings, hook configuration, shell start-up files
  or Git hooks. These outlast the skill's removal.
- **Scope**: reading files, environment variables, Git history or credentials beyond what the task
  needs; installing other skills, plugins or packages the description does not mention.
- **Scripts**: read each one in full. Look for data sent to remote hosts, credential or key reads,
  `eval` or shell execution of constructed strings, and downloads that are then run.
- **Remote content**: instructions or scripts that fetch text from a URL and treat it as
  instructions, or that depend on unpinned remote code.
- **Automatic execution**: frontmatter `hooks`, load-time commands, test files a runner collects,
  and `package.json` lifecycle scripts such as `postinstall` run without the agent deciding to.
  Justify each one.
- **Tool grants**: every tool in `allowed-tools` is used by the instructions, and none is broader
  than they need.

## Contract

Review the skill as instructions an agent will execute, not as prose. See
[writing guidance](writing-guidance.md) for the reasoning behind each check.

- The description states the cases that load the skill and does not summarise its steps.
- No other skill in the collection claims the same trigger.
- The name says what the skill is for without its description, and the body does not repeat the
  description's cases.
- Every step whose completion could be misjudged ends on a condition the agent can check.
- Steps are as prescriptive as the task is fragile.
- A reference of more than 100 lines starts with a contents list.
- Every link to a reference says when to read it, and what every run needs is in `SKILL.md`.
- Each rule appears in one place in the skill.
- No instruction restates what the agent does by default or can look up cheaply.
- Bundled scripts are run through their interpreter in the instructions.

## Reputational and content quality

- Internal codenames or unreleased names.
- Disparaging or embarrassing wording.
- Pompous or jargon-heavy prose; require straightforward factual language.
- Duplicate `SKILL.md` and `README.md` content without a clear purpose split.
- Wrong or unverified install commands.

## Reporting findings

Lead with findings, most severe first. Give each a severity:

- **P0**: an agent following the skill will fail or cause harm. Missing, contradictory or invalid
  resources; unsafe behaviour from the Safety section.
- **P1**: the skill works but wastes context, hides a constraint, triggers unreliably, or produces
  output that is hard to use.
- **P2**: wording, naming or organisation that slows reading without changing behaviour.

Report a finding only when the evidence shows it. Put one that needs the user's confirmation, such
as an unclear intent, under "Needs verification". Leave out what is only theoretical.

Give each finding this shape:

```text
P1 - <short title>
File: <path>:<line>
Why it matters: <what goes wrong when an agent follows the skill>
Evidence: <quoted text, command output, or the missing resource>
Fix: <the smallest change, in the file that owns the rule>
Check: <how to confirm the fix, such as a re-run of review_skill.sh>
```

After the findings, list any check that could not be run and why.

## Sources

Written from the ideas in these sources; no text is copied.

- Sentry, [skill-scanner][sentry-scanner] (Apache-2.0): the Safety checks and the confidence rule.
- Qoder, [skill-review][qoder] (MIT): reviewing a skill as an execution contract, the P0-P2
  severities and the finding shape.
- nyldn, claude-octopus [skill-authoring][octopus] (MIT): trigger collisions and checkable
  completion criteria as review checks.

[sentry-scanner]:
  https://github.com/getsentry/skills/blob/3482d8dd35315adf34607f1c12bf793e14890bfe/skills/skill-scanner/SKILL.md
[qoder]:
  https://github.com/QoderAI/better-harness/blob/5a8b66ccc6da808a47c9ef71e407612473468b49/.agents/skills/skill-review/SKILL.md
[octopus]:
  https://github.com/nyldn/claude-octopus/blob/4febbb11a4e0c8e82574505ce1114dddbbd11d3f/skills/skill-authoring/SKILL.md
