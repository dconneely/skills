---
ownership: authored
---

# Writing guidance

Use this reference when writing or rewriting a skill's description and body, and when reviewing
whether a skill's content will make an agent behave the same way on every run. The collection rules
in `SKILL.md` cover naming and layout; this covers the words.

## Descriptions

The description is the only part of a skill an agent sees before deciding to load it, and it sits in
context on every turn. It decides when the skill runs.

- State what the skill does, then each distinct case that should load it. A case is distinct when it
  sends the agent down a different path, such as creating a skill or reviewing one.
- Give one trigger per case. Synonyms for the same case add length without adding reach.
- Do not summarise the steps. An agent given a summary of the workflow in the description can follow
  the summary and skip the body.
- Name the nearest case the skill does not cover when another skill or the agent's default handles
  it ("Not for other CI systems").
- Before adding a trigger, check that no other skill in the collection already claims it. Two skills
  with the same trigger make both less reliable to reach; extend the existing skill instead.
- Test a changed description with a trigger test set, not by reading it. Ask the user to invoke
  `/evaluate-agent-instructions` or their agent's equivalent explicit skill invocation to plan or
  run it.

## Steps and completion conditions

- Separate steps (ordered actions) from reference (rules and facts consulted on demand). A skill can
  be all steps, all reference, or both.
- End every step on a condition the agent can check: "every changed file is listed in the report",
  not "review the changes". A vague condition lets the agent stop on something that only looks
  finished.
- Make the condition exhaustive where completeness matters: "every rule applied", "every finding has
  a file and line".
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

- Include what the agent would not do or know without the skill: the convention nobody wrote down,
  the reason behind a choice, the tool behaviour that surprises. An instruction the agent already
  follows by default costs context and changes nothing; delete the whole sentence.
- Do not copy what the agent can look up cheaply in the environment (a `--help` output, a config
  file, the directory layout). A copy goes stale; point to the source instead.
- Keep each rule in one place in the skill, and link to it from elsewhere.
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

[pocock]:
  https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/skills/productivity/writing-for-agents/SKILL.md
[superpowers]:
  https://github.com/obra/superpowers/blob/5bf4e78011075bcfc0dc295f0724994cd123ee71/skills/writing-skills/SKILL.md
[octopus]:
  https://github.com/nyldn/claude-octopus/blob/4febbb11a4e0c8e82574505ce1114dddbbd11d3f/skills/skill-authoring/SKILL.md
[sentry-writer]:
  https://github.com/getsentry/skills/blob/5a64b36c62d042d3981b7937d9d6ca7bd1753b9a/skills/skill-writer/SKILL.md
