---
ownership: authored
---

# Disclosure review

Find what the owner would regret showing, in every place a reader could look. Run the tools first,
then read for what they cannot judge.

## Run the tools

Use those available, and list the others as not run. Ask before installing one. Redact their output,
so that a secret does not enter the conversation.

| Covers                                     | Command                                                    |
| ------------------------------------------ | ---------------------------------------------------------- |
| Secrets in every commit                    | `gitleaks git --redact -v .`                               |
| Secrets in the working tree                | `gitleaks dir --redact -v .`                               |
| Personal details in current files          | `prek run --stage manual check-pii-files --all-files`      |
| Personal details in the history            | `prek run --stage manual check-pii-history`                |
| Author and committer names and emails      | `git log --all --format='%an <%ae>%n%cn <%ce>'`, then sort |
| Commit messages in full, merges included   | `git log --all --format='%h %s%n%b'`                       |
| Tags and their messages, branches, remotes | `git for-each-ref`, `git tag -n99`, `git remote -v`        |

The `check-pii` hooks come from the [hooks repository](repository-files.md#hooks). They leave out
merge commits and the author and committer fields, and read only text. `gitleaks dir` also reads
ignored files, which are not published; say which findings are in those.

Read the history in the conversation, a commit or a path at a time if it is long. Do not save a copy
of it, or a scan report, to a file: that file holds what the review found, and is likely to be left
behind.

TruffleHog can test whether a credential is live by sending it to the provider. Use
`--no-verification` unless the user agrees to that.

## Read for judgement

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
such as a rule against committing them, is not a finding.

### Binary metadata

Use `exiftool` if it is installed. Otherwise Git can print each run of readable text (verified on
Windows), where a search for a field's name may show the name without its value:

```sh
git grep -a -n -o -E '[[:print:]]{8,}' -- '*.png' '*.pdf'
```

Name every binary type the repository has, and put a branch before `--` to read one that is not
checked out. Ignore the runs of random characters. A field that is compressed or stored as numbers,
such as a photograph's GPS position, does not appear, so say that it was not checked.

## Check what GitHub already holds

For a repository with a remote, list these with `gh`, since changing the visibility publishes them
too: open and closed issues and pull requests with their comments, releases and their assets,
Actions logs and artefacts, branches other than the default, the description and the homepage.

## Report

- Give each finding its file and line, or its commit and field; what kind of thing it is; why it
  could be regretted; and the smallest fix. Never repeat the value.
- Put a live credential first. Revoking it at the provider comes before anything else, because
  removing it from the repository does not make it safe.
- Do not ask about each category. Report what was found, and let the user accept or fix it.
- Offer to add a missed pattern to the machine-local `check-pii` patterns file, so the hook catches
  the next one.
