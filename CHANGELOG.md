# Changelog

All notable changes to this project are documented here, following
[Keep a Changelog](https://keepachangelog.com) and [Semantic Versioning](https://semver.org).
Entries describe effects users can see, under `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`
or `Security` - never internal refactors.

## [Unreleased]

### Added

- `collaborating-with-other-agents`, a skill for a lead-developer/lead-reviewer protocol with
  model-and-repository identities, Herdr transport, untrusted review input and reasoned pushback.

### Changed

- `writing-git-commit-messages` and `writing-documentation` refer to a commit by what it changed and
  to a release by its tag, not by commit ID, and drop a reference the reader does not need, except
  where the ID is the mechanism (a pinned dependency or a provenance URL).
- `securing-by-design`'s threat-model template records the revision modelled by its release tag or
  commit subject as well as its commit SHA.
