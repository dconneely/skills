---
name: reviewing-for-disclosure
description: >-
  Review a Git repository, or only the commits about to be pushed, for private data and anything
  else its owner would regret showing: secrets, personal details, employer or client information,
  machine details and embarrassing content, in files, history, messages and metadata. Load it before
  answering any question about whether private data, PII or a secret is, or ever was, in a
  repository, however narrow, such as whether a password was ever committed or the history names a
  customer; and when asked whether a repository or a set of commits is safe to publish, push or
  share. Reads and reports only. Not for finding vulnerabilities in code.
---

# Reviewing for Disclosure

Find what the owner would regret showing, in every place a reader could look. Run the tools first,
then read for what they cannot judge.

Change nothing: no edit, commit, setting or push, even to fix a finding. Report it, and leave the
fix to the user or to the skill that asked for this review.

## Choose the Scope

- **Whole repository**: the default, and always the scope before a repository is first published or
  first pushed to a public remote. Every section below applies.
- **A range of commits**, when the user or the calling skill names one or asks about what is about
  to be pushed. Without a named range, take the commits that no remote has:
  `git log HEAD --not --remotes`. Read all of each commit, not only the final difference, because a
  value added by one commit and removed by the next is still published. Follow
  [Review a range](#review-a-range) in place of the history commands, and leave out what GitHub
  already holds.

Uncommitted changes are in neither. If there are any, say that they were not reviewed. Done when the
scope is stated, with its first and last commit if it is a range.

## Run the Tools

Use those available, and list the others as not run. Ask before installing one. Redact their output,
so that they do not display a secret. Git's own output is not redacted: if a patch or a file
displays a credential, say so in the report, without the value.

| Covers                                     | Command                                                    |
| ------------------------------------------ | ---------------------------------------------------------- |
| Secrets in every commit                    | `gitleaks git --redact -v .`                               |
| Secrets in the working tree                | `gitleaks dir --redact -v .`                               |
| Personal details in current files          | `prek run --stage manual check-pii-files --all-files`      |
| Personal details in the history            | `prek run --stage manual check-pii-history`                |
| Author and committer names and emails      | `git log --all --format='%an <%ae>%n%cn <%ce>'`, then sort |
| Commit messages in full, merges included   | `git log --all --format='%h %s%n%b'`                       |
| Tags and their messages, branches, remotes | `git for-each-ref`, `git tag -n99`, `git remote -v`        |

The `check-pii` hooks come from the [hooks repository](https://github.com/dconneely/hooks), and run
only where the repository's hook configuration has them. They leave out merge commits and the author
and committer fields, and read only text. `gitleaks dir` also reads ignored files, which are not
published; say which findings are in those.

Read the history in the conversation, a commit or a path at a time if it is long. Do not save a copy
of it, or a scan report, to a file: that file holds what the review found, and is likely to be left
behind.

TruffleHog can test whether a credential is live by sending it to the provider. Use
`--no-verification` unless the user agrees to that.

### Review a range

Replace `BASE..HEAD` with the range. Where no remote has any of the commits, review the whole
repository instead.

| Covers                                | Command                                                    |
| ------------------------------------- | ---------------------------------------------------------- |
| Secrets in the range                  | `gitleaks git --redact -v --log-opts="BASE..HEAD" .`       |
| Names, emails and full messages       | `git log --format='%h %an <%ae> %cn <%ce>%n%B' BASE..HEAD` |
| Every change, merge changes included  | `git log -p --cc BASE..HEAD`                               |
| Files, for binary ones and their type | `git log --name-status BASE..HEAD`                         |

`check-pii-history` has no range: run it, and report only what falls in these commits. Check the
names of the branch and tags to be pushed too, and the messages of the tags.

## Read for Judgement

Check the current files, then the history's messages and deleted files, for:

- **Messages**: the body of every commit, merge commits included, and of every tag. A harmless
  subject can have a body that names a client, a ticket or a relative.
- **People**: names, contact details, addresses and habits of the owner or anyone else, including
  opinions about them.
- **Employers and clients**: any mention by name, and code, documents, internal addresses, ticket
  keys or project names that came from work.
- **Machines and networks**: user names, home-directory and checkout paths, host names, private
  addresses, installed software, and logs or test output that contain them.
- **Other projects**: private repositories mentioned by name, and criticism of someone else's work.
- **Rights**: copied code, text, images, fonts, sounds, ROMs or data without a licence that allows
  republishing.
- **Tone**: jokes, complaints, insults and frustrated commit messages.
- **Agent material**: transcripts, prompts, plans and research notes that quote private sources.
- **Binary files**: metadata in images, recordings, PDFs and office documents, and what a screenshot
  shows. Looking at a picture does not show its metadata; see below.
- **The name and description** of the repository, which are the first things a reader sees.

In a large repository, search for likely terms and read the documentation, configuration, test data
and commit messages in full; say which files were only searched. Text that merely discusses secrets,
such as a rule against committing them, is not a finding, and nor is an obvious placeholder, such as
`change-me` or an `example.com` address.

### Binary Metadata

Use `exiftool` if it is installed. Otherwise Git can print each run of readable text (verified on
Windows), where a search for a field's name may show the name without its value:

```sh
git grep -a -n -o -E '[[:print:]]{8,}' -- '*.png' '*.pdf'
```

Name every binary type the repository has, and put a branch before `--` to read one that is not
checked out. Ignore the runs of random characters. A field that is compressed or stored as numbers,
such as a photograph's GPS position, does not appear, so say that it was not checked.

## Check What GitHub Already Holds

For a repository with a remote, list these with `gh`, since changing the visibility publishes them
too: open and closed issues and pull requests with their comments, releases and their assets,
Actions logs and artefacts, branches other than the default, the description and the homepage.

## Report

- Give each finding its file and line, or its commit and field; what kind of thing it is; why it
  could be regretted; and the smallest fix. Never repeat the value.
- Mark each finding **private** or **judgement**. Private data is a credential; a personal detail of
  anyone, the owner included; confidential employer or client information; or a detail of a machine
  or network. The rest, such as tone, rights and criticism, is judgement. When unsure, mark it
  private.
- The author name and address that the remote's published commits already carry, and the owner's
  name in a licence, are not findings. Before a first publication, report the owner's own author
  name and address as a judgement finding, for the owner to accept. Any other identity is private.
- Put a live credential first. Revoking it at the provider comes before anything else, because
  removing it from the repository does not make it safe.
- Do not ask about each category. Report what was found, and let the user accept or fix it.
- Offer to add a missed pattern to the machine-local `check-pii` patterns file, so the hook catches
  the next one.
- State what was not checked, and why.
- Decide the verdict. It is incomplete only when commits, files or messages in the scope were
  neither read nor searched. A tool that is missing or was refused, or metadata that cannot be
  decoded, is listed as not checked and does not make it incomplete.

The verdict is one of these lines, exactly as written:

```text
Verdict: private data found
Verdict: no private data found
Verdict: incomplete
```

How to finish depends on who asked for the review:

- **The user did**: reply with the report. Make the verdict its last line, after every offer,
  question and next step, even if the report also opens with it, and add nothing to that line.
- **Another skill did**, such as one that is pushing commits: write no report yet, because your
  reply would end the turn with that skill's work unfinished. Take the findings and the verdict to
  its next step now. That step says what to do and what to tell the user.
