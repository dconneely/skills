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
| Tags and their messages, branches, remotes | `git for-each-ref`, `git tag -n99`, `git remote -v`        |

The `check-pii` hooks come from the [hooks repository](repository-files.md#hooks). They leave out
merge commits and the author and committer fields, and read only text. `gitleaks dir` also reads
ignored files, which are not published; say which findings are in those.

TruffleHog can test whether a credential is live by sending it to the provider. Use
`--no-verification` unless the user agrees to that.

## Read for judgement

Check the current files, then the history's messages and deleted files, for:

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
- **Binary files**: metadata in images, PDFs and office documents, and what a screenshot shows.
- **The name and description** of the repository, which are the first things a reader sees.

In a large repository, search for likely terms and read the documentation, configuration, test data
and commit messages in full; say which files were only searched. Text that merely discusses secrets,
such as a rule against committing them, is not a finding.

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
