---
ownership: authored
adaptedFrom: https://github.com/github/awesome-copilot/tree/df566343b3a685e821f8ebe8ea70a2a8eb8b857b/skills/github-actions-hardening
license: MIT
copyright: "GitHub, Inc."
modified: "New text adapting the source's procedure and guidance. Full terms in ../LICENCE."
---

# Untrusted Input: Additions

Read this with [untrusted-input.md](untrusted-input.md), which it extends.

## More Untrusted Contexts

- `github.event.pages[*].page_name`, from the [`gollum` event][gollum]: a wiki page name, set by
  anyone who can edit the wiki.

Values that GitHub sets, such as `github.sha`, `github.repository` and `github.run_id`, are not
attacker-controlled. Passing them through `env:` as well costs nothing, and keeps the rule simple to
check: no `${{ }}` inside a `run:` block at all.

## Action Inputs Are Data Only If the Action Keeps Them So

Passing an untrusted value to an action's `with:` input is safe only if the action treats the input
as data. A composite action that writes `${{ inputs.title }}` into one of its own `run:` steps
re-creates the injection inside the action.

- Before relying on an input being safe, read how the action uses it.
- In a composite action you write, apply the same rule to its inputs: pass each one to its `run:`
  steps through `env:`, never as `${{ inputs.* }}` in the script.
- Where a value has a known shape, validate it before use. For example, reject a branch name that
  does not match `^[A-Za-z0-9._/-]+$`.

## Writing to `GITHUB_ENV` and `GITHUB_OUTPUT`

`$GITHUB_ENV` and `$GITHUB_OUTPUT` are [environment files][env-files]: each line written to one sets
a variable or an output. A value that contains a newline can therefore add lines of its own. Through
`$GITHUB_ENV`, those lines set environment variables for every later step in the job, which can
change what those steps run.

- Never write untrusted data to `$GITHUB_ENV`, `$GITHUB_OUTPUT` or `$GITHUB_PATH`, in single-line or
  multi-line form.
- GitHub's multi-line form, `name<<delimiter`, is safe only if the delimiter cannot occur on a line
  of its own in the value. GitHub's documentation says not to use it for a completely arbitrary
  value, and to write the value to a file instead. Untrusted event data is arbitrary.
- To hand an untrusted value to a later step, give that step its own `env:` entry for the same
  expression. To hand it to a later job, write it to a file under `$RUNNER_TEMP` and pass the file
  as an artifact, then read the file as data.
- For a multi-line value the workflow produces itself, such as a command's output, use a random
  delimiter rather than a fixed word such as `EOF`:

```yaml
- name: Save the changed file list
  id: changes
  run: |
    delimiter="$(dd if=/dev/urandom bs=15 count=1 status=none | base64)"
    {
      printf 'files<<%s\n' "$delimiter"
      git diff --name-only HEAD~1
      printf '%s\n' "$delimiter"
    } >> "$GITHUB_OUTPUT"
```

An output set this way is still untrusted if any part of it came from untrusted data, such as file
names in a pull request. A later step reads it through `env:`, like any other untrusted value.

## Sources

- GitHub, [Workflow commands: environment files][env-files]
- GitHub, [Workflow commands: multiline strings][multiline]
- GitHub, [Script injections][script-injections]
- GitHub, [Webhook events and payloads: `gollum`][gollum]

[env-files]:
  https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#environment-files
[gollum]: https://docs.github.com/en/webhooks/webhook-events-and-payloads#gollum
[multiline]:
  https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#multiline-strings
[script-injections]: https://docs.github.com/en/actions/concepts/security/script-injections
