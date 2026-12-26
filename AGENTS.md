# Agent instructions

Rules for changing this repository. They apply to humans and coding agents alike.

## Documentation

Read `DOC-MAP.md` first; it says where each fact belongs.

Before you edit:

- Change the specification only to match behaviour, and tell the owner. Purpose and scope aren't
  yours to revise.
- Log each user-visible change in `CHANGELOG.md`, under `## [Unreleased]`, as you make it.
- You may create a decision record as `proposed`, copying `docs/decisions/0000-template.md` rather
  than an existing record, and change a `proposed` one. **Accepting, rejecting, reopening
  (`accepted` to `proposed`), deprecating and deleting a record each need the owner's explicit
  permission, asked for first; being told one was agreed or settled is not that permission. Changing
  any word of an accepted record, a path included, means reopening it.** This is absolute.
- On accepting, set `decision-makers` and `date`, then commit. Undo a rejected change to a reopened
  record by restoring its accepted version.
- Cite records as `ADR-NNNN`, and fix every citation a change makes untrue in the same commit.
- After creating or changing a record, run `sh tools/doc-kit-index-decisions.sh` to regenerate the
  decisions index, if kept.
- Delete finished plan entries; don't mark them done.
- Adding a document means updating `DOC-MAP.md` in the same commit.

## No personal information or secrets

This repository is meant to be public. Nothing committed may contain the owner's name (other than in
a licence's copyright line or a decision record's `decision-makers`), an email address, a user name
(other than in the GitHub address of one of the owner's public repositories, where a reader needs
it), a path into a home directory in any spelling, a machine name, or any token, key or account ID.
That includes test fixtures, examples and commit messages: use obviously made-up values outside any
home directory, such as `D:\work\project`, and avoid email-shaped examples entirely.

## Copied and adapted material

A file copied or adapted from a third party's project says so in the file itself, not only in a
`LICENCE` elsewhere, so that it carries its terms wherever it is copied next:

- where it came from: a URL pinned to a commit or release;
- its licence, as an SPDX identifier, and its copyright holder as the source states it;
- whether it was changed, and how, in a sentence. Apache-2.0 requires this notice in every changed
  file.

Markdown carries these as front-matter keys: `sourceURL` for a copy or `adaptedFrom` for an
adaptation, then `license`, `copyright` and `modified`. A skill's `SKILL.md` puts them under
`metadata`, beside its `license` field. The full licence text stays in the skill's `LICENCE`. A file
written from a source's ideas without copying its text only cites the source.

## Skills

A skill works in any repository and with any agent that reads the Agent Skills format. Its scripts
run on Windows, macOS and Linux; mark something non-obvious as "(verified)", naming the platform if
the others might differ, once you have run it.

## Writing

UK spelling and grammar in prose we write: docs, skills, comments and commit messages. Never in
quoted text: third-party material kept as copied, the title of a cited work, and identifiers a tool
defines keep their own spelling. Be terse: say it once, plainly, without filler. Name tools as their
own projects write them.

## Before committing

Install the hooks on every machine commits are made from (`docs/testing.md`, "Running them"); CI's
Lint job repeats them. Once the owner has pushed, check CI, and fix a failure before anything else.

## Commit messages

The first line follows Conventional Commits, `type: summary` or `type(scope): summary`, with the
summary starting in lower case. The body holds the history: what changed and why, what was tried
(including what didn't work), and before and after measurements.
