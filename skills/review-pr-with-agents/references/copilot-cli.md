---
ownership: authored
---

# Copilot CLI adapter

Read this when running the shared protocol in GitHub Copilot CLI. Use `running-agent-clis` and its
`references/copilot-cli.md` for native launch, completion, follow-up and permission mechanics. This
adapter owns only this review skill's invocation and task mapping.

## Invocation

From the repository being reviewed:

```text
/review-pr-with-agents https://github.com/OWNER/REPO/pull/NUMBER
/review-pr-with-agents base=origin/main
/review-pr-with-agents base=origin/main audit=true
/review-pr-with-agents base=origin/main mode=single
/review-pr-with-agents base=origin/main pass=2 final=true
```

These are this skill's argument conventions, not built-in `/review` flags. The first two use three
fresh discovery sessions followed by a separate fresh aggregation task. `audit=true` also requests
one fresh agent to examine rejected and disputed candidates. `mode=single` runs pass 1 directly; a
`pass` number selects that single-agent pass, with `final=true` on pass 2 adding the final pass's
checks.

After adding or changing an installed skill, `/skills reload` refreshes discovery. The collection's
installer links skill directories; alternatively, `copilot skill add ./skills` from the collection
root registers that directory in settings without copying the bundled references. Do not register or
install anything as part of a review run.

## Review task mapping

Use the native `task` tool with `agent_type: code-review` for each discovery request. Start three
new tasks with the same filled reviewer template, not three messages to an existing agent. Launch
them together. After all three reports are saved, start one separate fresh `code-review` task with
the filled aggregation template and all three original reports. Apply the confirmed roster's model
overrides through the task schema, and otherwise preserve configured defaults, as the execution
reference describes; neither reproduces GitHub's model routing.

Use `mode: sync` by default. The complete reviewer template is each discovery task's prompt, with
the shared checklist supplied by path. Apply the same `code-review` mapping to the aggregation task
and to an explicitly requested drop audit, using the relevant template and packet.

## External processes

For external reviewers in the confirmed roster, or if native delegation is disabled or unavailable,
start separate agent processes only with the user's approval. Use `collaborating-with-other-agents`
for the external collaboration protocol and `running-agent-clis` for CLI launch, permissions,
timeout and captured output. Its subprocess runner is distinct from native delegation; check its
supported CLIs before choosing it. Do not use Herdr unless the user explicitly requests a pane.
