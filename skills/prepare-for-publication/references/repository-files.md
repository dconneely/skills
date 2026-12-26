---
ownership: authored
---

# Repository files

What a repository should hold before it is pushed. Keep what already does the job, and follow the
repository's own instructions where they differ.

| File                      | Expected                                                                                              |
| ------------------------- | ----------------------------------------------------------------------------------------------------- |
| `.pre-commit-config.yaml` | the [standard hooks](#hooks), and those that suit the content                                         |
| `.github/dependabot.yml`  | an entry for [each ecosystem](#dependabot) present, including the hooks                               |
| `.gitattributes`          | line endings, from [the template](../templates/gitattributes)                                         |
| `.gitignore`              | build output, editor files, local settings and environment files                                      |
| `LICENCE` or `LICENSE`    | for a public repository; ask which licence, since the grant cannot be withdrawn from copies           |
| `README.md`               | what it is, its state, and how to build and run it, each command checked                              |
| `.github/workflows/`      | where CI exists, hardened with `securing-github-actions`; offer CI where there are tests but none     |
| `SECURITY.md`             | optional: private vulnerability reporting already gives a private channel                             |
| `AGENTS.md`, `CHANGELOG`  | optional: offer them where the project is still developed, following the owner's documentation system |

## Hooks

Start from [the template](../templates/pre-commit-config.yaml), or merge its hooks into an existing
configuration without removing any the project already has. It runs with
[prek](https://github.com/j178/prek), whose `builtin` repository plain pre-commit does not have. It
holds the file checks, Gitleaks and these from <https://github.com/dconneely/hooks>:

- `check-pii` and `check-pii-msg` on each commit, and `check-pii-files` and `check-pii-history` by
  hand;
- `lint-commit-msg`;
- `format-markdown` and `lint-markdown`;
- `sh-scripts-are-posix`, where there are shell scripts.

Read that repository's README before changing a hook's options. Then add hooks for the content:
ShellCheck for shell scripts, actionlint for workflows, `typos` for prose, and the formatter and
linter each language already uses in the project.

1. Write the configuration, then update the pins, which go stale in a template:
   `prek update --freeze --cooldown-days 7`. Done when each `rev` is a commit ID with a `# frozen:`
   comment naming its release.
2. Run `prek install`. Done when both the `pre-commit` and `commit-msg` hooks are installed.
3. Run `prek run --all-files`. Formatters rewrite files, so start from a clean tree. Done when a
   second run changes nothing and passes.
4. Run the history checks: `prek run --stage manual check-pii-history` and
   `prek run --stage manual gitleaks-history --all-files`. Done when both pass, or their findings
   have gone through the disclosure review.

Formatters and linters apply to current files only. To check old commit messages against
commitlint's rules, use its `--from` option, and report the result without rewriting for it.

In CI, skip `check-pii` and `check-pii-msg`: the identity and patterns they use are on the owner's
machine.

## Dependabot

Start from [the template](../templates/dependabot.yml). Declare every ecosystem the repository
contains and none it lacks: a wrong entry fails on each run. Look for manifests in subdirectories as
well as at the root. Common ones are `github-actions`, `pre-commit`, `gradle`, `maven`, `npm`,
`cargo`, `pip`, `uv`, `docker` and `docker-compose`; check
[the supported list](https://docs.github.com/en/code-security/reference/supply-chain-security/supported-ecosystems-and-repositories)
for the rest.

- Declare `pre-commit` in every repository with hooks. Keep the `# frozen:` comments: without one,
  Dependabot moves a pinned commit to the tip of the default branch rather than to a release.
- If CI does not run the hooks, say so in a comment on that entry: its pull requests are then
  untested until someone runs `prek run --all-files` on the branch.
