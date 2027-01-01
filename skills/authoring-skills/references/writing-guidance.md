---
ownership: authored
---

# Writing guidance

Use this reference when writing or reviewing a skill's description and body. The collection rules in
`SKILL.md` cover naming, layout and provenance.

## Descriptions

An agent decides whether to load a skill from its name and, where the host shows it, its
description. Codex CLI lists only names and locations by default from 0.176.0. Claude Code and
Antigravity list both, but drop descriptions when the list exceeds its budget: Claude Code those of
the least-used skills first, Antigravity the largest.

- Choose a name that says what the skill is for without its description.
- Put the main case first. Claude Code cuts each description at 1,536 characters, above the
  specification's limit of 1,024.
- State what the skill does, then one trigger for each distinct case that should load it. Synonyms
  for the same case add length without adding reach. A plain task the agent would otherwise do
  without the skill, such as fixing one test, is a case: name it if a trigger test shows it missed.
- Do not summarise the steps. An agent can follow the summary and skip the body.
- Name the nearest case the skill does not cover when another skill or the agent's default handles
  it ("Not for other CI systems"). Two skills that claim one trigger are both less reliable to
  reach.
- Do not repeat the cases in the body, which is read only once the skill has loaded.
- Test a changed description with a trigger test set, not by reading it. Ask the user to invoke
  `/evaluate-agent-instructions` or their agent's equivalent explicit skill invocation.

## Steps

- Number steps only where their order matters. Use exact commands where a mistake is costly or hard
  to undo; elsewhere give the outcome, the constraints and how to verify them.
- End a step on a condition the agent can check wherever its completion could be misjudged: "every
  changed file is listed in the report", not "review the changes".
- Where one skill calls another, say at the end of the called skill how to finish for a user and how
  for a calling skill, and have the caller name its own next step at the end of the request. An
  agent told to end with a report can stop there and leave the caller's steps undone.
- Run a bundled script through its interpreter (`sh scripts/check.sh`), not by bare path. Some
  packagers strip executable bits, and Windows does not use them.

## What to include

- Include what the agent would not do or know without the skill: a convention nobody wrote down, the
  reason behind a choice, a tool that behaves unexpectedly. Delete an instruction that the agent
  follows by default, and point to what it can look up cheaply instead of copying it.
- Tell preferences from capabilities. A preference, such as a policy, an approval step or a house
  format, cannot be inferred by any model: check it against the owner's wishes. A capability makes
  up for something models do badly: compare it with the model alone when models change, and cut it
  once it adds nothing.
- Use a hook for a check that must run every time and needs no judgement, and `AGENTS.md` or a
  path-scoped rule for a convention that always applies. A skill loads only when the agent chooses
  it.
- Keep what every run needs in `SKILL.md`, and move what only some runs need into `references/`
  behind a link that says when to read it. Start a reference of more than 100 lines with a
  `## Contents` list.
- Keep each rule in one place, and use one term for each concept. Before adding guidance, change the
  text that it narrows or replaces in the same edit.

## Sources

Written from the ideas in these sources; no text is copied.

- Matt Pocock, [writing-for-agents][pocock] (MIT): one trigger per branch, completion criteria, and
  the environment as source of truth.
- Jesse Vincent, superpowers [writing-skills][superpowers] (MIT): descriptions without workflow
  summaries, and running scripts through their interpreter.
- nyldn, claude-octopus [skill-authoring][octopus] (MIT, adapted from Matt Pocock's): trigger
  collisions across a collection.
- Sentry, [skill-writer][sentry-writer] (Apache-2.0): narrowing or replacing guidance before adding
  it.
- Anthropic, [Skill authoring best practices][anthropic]: degrees of freedom, and contents lists in
  long references.
- Anthropic, [Improving skill-creator][uplift]: capability and preference skills.
- Host listing behaviour: [Claude Code][claude-code], [Codex][codex] and [Antigravity][antigravity],
  read on 2026-12-28.

[anthropic]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[uplift]:
  https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills
[claude-code]: https://code.claude.com/docs/en/skills
[codex]: https://learn.chatgpt.com/docs/build-skills
[antigravity]: https://antigravity.google/docs/skills/
[pocock]:
  https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/skills/productivity/writing-for-agents/SKILL.md
[superpowers]:
  https://github.com/obra/superpowers/blob/5bf4e78011075bcfc0dc295f0724994cd123ee71/skills/writing-skills/SKILL.md
[octopus]:
  https://github.com/nyldn/claude-octopus/blob/4febbb11a4e0c8e82574505ce1114dddbbd11d3f/skills/skill-authoring/SKILL.md
[sentry-writer]:
  https://github.com/getsentry/skills/blob/5a64b36c62d042d3981b7937d9d6ca7bd1753b9a/skills/skill-writer/SKILL.md
