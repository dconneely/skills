---
ownership: authored
---

# Writing guidance

Use this reference when writing or rewriting a skill's description and body, and when reviewing
whether a skill's content will make an agent behave the same way on every run. The collection rules
in `SKILL.md` cover naming and layout; this covers the words.

## Contents

- Descriptions
- Steps and completion conditions
- The form of an instruction
- What to include
- Scripts
- Sources

## Descriptions

An agent decides whether to load a skill from its name and, where the host shows it, its
description. Codex CLI lists only names and locations by default from 0.176.0. Claude Code and
Antigravity list both, but drop descriptions when the list exceeds its budget: Claude Code those of
the least-used skills first, Antigravity the largest.

- Choose a name that says what the skill is for without its description.
- Put the main case first. Claude Code cuts each description at 1,536 characters, above the
  specification's limit of 1,024.
- State what the skill does, then each distinct case that should load it. A case is distinct when it
  sends the agent down a different path, such as creating a skill or reviewing one.
- Give one trigger per case. Synonyms for the same case add length without adding reach. A plain
  task the agent would otherwise do without the skill, such as fixing one test, is a case, not a
  synonym: name it if a trigger test shows it missed.
- Do not summarise the steps. An agent given a summary of the workflow in the description can follow
  the summary and skip the body.
- Name the nearest case the skill does not cover when another skill or the agent's default handles
  it ("Not for other CI systems").
- Before adding a trigger, check that no other skill in the collection already claims it. Two skills
  with the same trigger make both less reliable to reach; extend the existing skill instead.
- Do not repeat the cases in the body, which is read only once the skill has loaded. Keep a boundary
  there only if it changes what the agent does next, such as handing part of the task to another
  skill.
- Test a changed description with a trigger test set, not by reading it. Ask the user to invoke
  `/evaluate-agent-instructions` or their agent's equivalent explicit skill invocation to plan or
  run it.

## Steps and completion conditions

- Separate steps (ordered actions) from reference (rules and facts consulted on demand). A skill can
  be all steps, all reference, or both.
- Match how prescriptive a step is to how fragile the task is: exact commands and a fixed order
  where a mistake is costly or hard to undo; the outcome, the constraints and how to verify them
  where several approaches work.
- Number steps only where their order matters.
- End a step on a condition the agent can check wherever its completion could be misjudged: "every
  changed file is listed in the report", not "review the changes". A vague condition lets the agent
  stop on something that only looks finished. Leave it out where it would only restate the action.
- Make the condition exhaustive where completeness matters: "every rule applied", "every finding has
  a file and line".
- Where one skill calls another, say at the end of the called skill how to finish for a user and how
  for a calling skill, and have the caller name its own next step at the end of the request. The
  called skill's ending is the newest instruction the agent has read, so an agent told to end with a
  report can stop there and leave the caller's steps undone.
- Keep what every run needs in `SKILL.md`, and move what only some runs need into `references/`
  behind a link that says when to read it. The link's wording decides whether the agent follows it.

## The form of an instruction

Choose the form from the failure the instruction corrects. The form that fixes one kind of failure
can make another worse.

| The agent without the instruction                   | Write                                                                    |
| --------------------------------------------------- | ------------------------------------------------------------------------ |
| Knows a rule but breaks it under pressure           | A prohibition, with the specific workarounds it closes                   |
| Produces output of the wrong shape                  | A recipe: what the output is, its parts and their order                  |
| Leaves out a required part of something it produces | A required slot in the template it fills in                              |
| Should act differently depending on a condition     | A conditional on something it can observe ("if `config.sh` exists, ...") |

A prohibition names the forbidden behaviour and so brings it into the agent's attention. For the
last three kinds of failure, state the wanted behaviour instead. Where a prohibition is needed, add
the positive target beside it. Avoid "do not X unless Y": the exception reopens the rule.

## What to include

- Decide what kind of content each part is. A preference, such as a policy, an approval step or a
  house format, cannot be inferred by any model: check it against the owner's wishes. A capability
  makes up for something models do badly, and becomes redundant as they improve: compare it with the
  model alone when models change, and cut it once it adds nothing.
- Use a hook for a check that must run every time and needs no judgement, and `AGENTS.md` or a
  path-scoped rule for a convention that always applies. A skill loads only when the agent chooses
  it.
- Include what the agent would not do or know without the skill: the convention nobody wrote down,
  the reason behind a choice, the tool behaviour that surprises. An instruction the agent already
  follows by default costs context and changes nothing; delete the whole sentence.
- Do not copy what the agent can look up cheaply in the environment (a `--help` output, a config
  file, the directory layout). A copy goes stale; point to the source instead.
- Keep each rule in one place in the skill, and link to it from elsewhere.
- Start a reference of more than 100 lines with a `## Contents` list, since an agent may read only
  its beginning before deciding whether to go on.
- Before adding guidance, decide which existing text it narrows, replaces or makes redundant, and
  change that text in the same edit.
- Use one term for each concept throughout the skill, so the agent does not treat two words as two
  things.

## Scripts

- In the instructions, run a bundled script through its interpreter (`sh scripts/check.sh`,
  `python3 scripts/check.py`), not by bare path. Some packagers strip executable bits, and Windows
  does not use them.
- Make a script's output say what failed and where, and exit non-zero on failure, so the agent can
  act on it without reading the script.

## Sources

Written from the ideas in these sources; no text is copied.

- Matt Pocock, [writing-for-agents][pocock] (MIT): one trigger per branch, completion criteria,
  information hierarchy, prohibition and negation, no-ops, the environment as source of truth.
- Jesse Vincent, superpowers [writing-skills][superpowers] (MIT): descriptions without workflow
  summaries, matching the form of guidance to the failure, running scripts through their
  interpreter.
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
