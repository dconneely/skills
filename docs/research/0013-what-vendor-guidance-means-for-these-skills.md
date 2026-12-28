# What vendor guidance means for these skills

**Confidence:** medium - the vendors' pages were read directly or through a fetching agent that
quoted them, and the skills' sizes and front matter were measured, but which passages the guidance
makes redundant is inferred from earlier evaluations, mostly with low-cost models. No cut has been
tested.

Surveyed on 2026-12-28. Scope: what Anthropic, OpenAI, Google and the Agent Skills project publish
about writing skills and about instructions written for older models, compared with the 14 skills in
this repository. Method: read each page, measure the skills against its limits, and compare its
advice with research notes 0003 to 0012. Four agents' reviews of the skills on the same day
suggested further sources and changes; only claims checked against a cited page or this repository
are used. Most of the pages are undated, and none has a revision to pin.

## Finding

The guidance makes no skill here obsolete, and all four reviews agree. Anthropic, Google and Agent
Skills ask authors to leave out what the agent already knows, and OpenAI suggests testing without
broad instructions. The evaluations show which skills hold such text:

| Skill                     | What the evaluations found the skill adds                                                                                                         | What they found it does not add                                | Note |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- | ---- |
| `formatting-markdown`     | A fallback format where the repository has none; no tool downloads without permission                                                             | Better formatting where the project has its own configuration  | 0007 |
| `writing-documentation`   | Meaning kept in a rewrite, on two of three harnesses; no unsupported claims in design notes                                                       | A better README or how-to                                      | 0008 |
| `writing-commit-messages` | Its message shape, the project's commitlint types, a message per unrelated group and past-tense evidence, but also more untrue side-effect claims | Most of its content rules, which low-cost models follow anyway | 0006 |
| `securing-by-design`      | A threat model file that passes its validator, in 6 of 9 runs on code                                                                             | More weaknesses found, at 3 to 8 times the cost                | 0012 |
| `running-agent-clis`      | Not measured; only its triggering was                                                                                                             | Loads for native subagent questions: 0 of 12 in Claude Code    | 0010 |
| `securing-github-actions` | Every check passed in 9 of 9 edit runs on Antigravity CLI, against 0 of 9 without it                                                              | -                                                              | 0003 |

The other skills have no output evaluation, apart from the small one of
`evaluate-agent-instructions` in note 0006, so whether their text is redundant is unknown.

Anthropic's distinction between two kinds of skill says what to do with each. A skill that encodes a
preference, such as `update-gradle-dependencies`' seven-day wait or `prepare-for-publication`'s
approvals, stays useful however good the model is, as long as it matches what the owner wants. One
that adds a capability, such as `testing-spring-boot`'s Spring Boot 4 facts, can become unnecessary,
and only a comparison with the model alone shows when.

Against the published limits and advice:

| Guidance                                                                      | Source                  | These skills                                                                                                     |
| ----------------------------------------------------------------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Body under 500 lines and 5,000 tokens                                         | Agent Skills            | Met: the longest, `securing-github-actions`, is about 4,200 tokens at four characters a token                    |
| Description of at most 1,024 characters                                       | Agent Skills            | Met: the longest is 616                                                                                          |
| No capitals for emphasis, and no "be thorough" or "keep going"                | Claude Code             | Met: none found                                                                                                  |
| A contents list in a reference of more than 100 lines                         | Anthropic               | Met; `review_skill.sh` warns when an authored one lacks it                                                       |
| A description shown in full in the skill listing                              | Claude Code             | Met: the listing cuts each at 1,536 characters                                                                   |
| A file read whole in one call: 800 lines or 45 KiB                            | Google                  | Met by every `SKILL.md`                                                                                          |
| Match how prescriptive a step is to how fragile the task is                   | Anthropic, Agent Skills | In `authoring-skills`' writing guidance; not yet applied to the existing skills                                  |
| Choose a name that describes the task, since the description may not be shown | OpenAI                  | In the writing guidance; `securing-by-design` is the least clear name without its description                    |
| Use only the specification's front-matter fields outside Claude Code          | Claude Code             | The four explicit-only skills set `disable-model-invocation`, so uploading them to claude.ai fails with an error |

Checkable completion conditions are not outdated. Claude Code's guidance retires "keep going" but
says that giving Claude a check to pass is "still worth doing", and Anthropic's authoring page still
recommends step-by-step workflows and validation loops.

### Descriptions should not be shortened on this evidence

The hosts treat a long description differently. Codex CLI does not show it by default, Antigravity
drops the largest first when its 20,000-token budget is full, and Claude Code drops those of the
least-used skills first. OpenAI asks for descriptions as short as possible, and Anthropic's prompt
audit flags lists of near-synonymous triggers. The same audit accepts trigger text tuned against an
evaluation, as five of these were: naming plain tasks raised loads in Claude Code (notes 0003 and
0011). The ten automatic descriptions total about 4,800 characters, far below Antigravity's budget.
A shorter one therefore needs its own trigger test on each host it is meant to help.

### Which skills need to load by themselves

Ten of the 14 skills load automatically, and their descriptions, about 4,800 characters in all, are
offered in every session. For three of them the evidence for that is weak:

- `securing-by-design` found no more weaknesses than the model alone (note 0012), so an ordinary
  design-security question loses little without it. What it adds, a validated threat model, is
  something a user asks for by name.
- `collaborating-with-other-agents` can start other agents, which cost money, as the explicit-only
  `review-pr-with-agents` does. It loaded in 25 of 32 Claude Code runs (note 0011), but in none of 4
  for delegating a rename to OpenCode. Loading it only on request would also withhold its
  untrusted-input rules when a user pastes in another agent's review.
- `formatting-markdown` and `writing-documentation` each tell the agent to combine it with the
  other, and the first made no measured difference to quality beyond its fallback format and
  download rule (note 0007). Their triggers differ, though: `formatting-markdown` loaded in 4 of 4
  Claude Code runs for a rewrap and for a markdownlint complaint, while `writing-documentation`
  loaded in 5 of 16 on its held-back requests (note 0008), so a merged description needs its own
  trigger test.

An agent cannot be relied on to load an explicit-only skill that another skill names. Claude Code
blocks the load unless the user's message contains `/<skill-name>`, Copilot CLI 1.0.122 refused one
in a `-p` run, and Antigravity CLI 1.5.32 loaded one only when the prompt started with
`/<skill-name>`. `review-pr-with-agents` tells the agent to use `collaborating-with-other-agents`
for external reviewers, so that instruction would stop working if the second became explicit-only.

The other divisions hold. `running-agent-clis` is apart from `collaborating-with-other-agents`
because its facts go stale with each CLI release (note 0005). `evaluate-agent-instructions` is
explicit-only because it can start paid runs, and `authoring-skills` is not. `securing-by-design`
and `securing-github-actions` share neither triggers nor references.

## Evidence

- Anthropic, [_Skill authoring best practices_][anthropic]. "Only add context Claude doesn't already
  have"; test with every model the skill will run on; run the task without the skill first, then
  write the least that closes the gap. It says Claude needs no "writing skills" skill to create one,
  which bears on `authoring-skills`' general advice but not on its collection rules or script.
- Anthropic, [_Best practices for Claude Code_][claude-code]. Its section "What you can stop doing"
  lists seven habits, most of them "workarounds for something the model couldn't reliably do yet".
  They concern emphasis, effort phrases, persistence, context, subagents and describing the
  repository's layout. None concerns the domain advice these skills hold.
- Anthropic, [_Extend Claude with skills_][claude-code-skills]. After compaction, Claude Code keeps
  the first 5,000 tokens of each invoked skill, within 25,000 for all of them. The skill listing has
  1% of the context window, and loses the least-used skills' descriptions first. Packaging, the
  Skills API and claude.ai uploads refuse a field outside the specification; Claude Code ignores one
  it does not know. A skill with `disable-model-invocation` has no description in context, and
  Claude can load it only if the user's message contains `/<skill-name>` as a separate word.
  `/skill-doctor` reports each skill's cost and use, and `prompt-audit` flags instructions written
  for older models.
- Anthropic, [_Prompting Claude Opus 5.6_][opus]. Keep prompts written for Opus 5.5, and change them
  only where a listed behaviour appears. The model can treat another agent's warning as a rule,
  which supports `collaborating-with-other-agents`' rule that review input is untrusted.
- OpenAI, [_Build skills_][openai-skills]. Codex CLI 0.176.0 and later leaves descriptions out of
  the initial skill list by default; `omit_skill_descriptions = false` restores them. Codex reads
  `~/.agents/skills` and follows symbolic links, so `install.sh`'s links suit it.
- Anthropic, [_Prompt audit_][prompt-audit], the text behind `/doctor prompt-audit`. It flags
  numbered steps for judgement tasks, prohibitions against failures the model would not make, and
  trigger lists. It keeps context only the author knows, and duplication that causes no conflict
  ("Working redundancy is not cruft").
- Anthropic, [_Improving skill-creator_][uplift], 2026-03-03. Separates "capability uplift" from
  "encoded preference" skills. A base model that passes the evaluation without the skill is a sign
  that the skill is no longer necessary.
- OpenAI, [_Rethinking skills and prompts for GPT-6 Astra_][openai-astra]. Descriptions "as short as
  possible while making it clear when the model should use them"; a skill with several workflows
  should have a short root document that points to the rest, as `securing-github-actions` does; and
  detailed recipes can now hinder. It reports no measurements.
- OpenAI, [_Using GPT-6.3_][openai-model]. Try removing broad instructions on formatting, coding
  style and front-end design one at a time, keep the conventions the work relies on, and compare
  each change on the same tasks. It is written for one model.
- Google, [_Agent skills_][antigravity] for Antigravity. Omit general coding advice the agent
  already knows, and split unrelated workflows. Skills share a 20,000-token budget with subagents,
  workflows and MCP tools, and the largest are cut to their names first. Every client reads
  `~/.agents/skills/`; the CLI also reads `~/.gemini/antigravity-cli/skills/`, so `install.sh` links
  each skill where `agy` looks twice.
- Agent Skills, [_Best practices_][as-practices] and [_Evaluating skill output quality_][as-evals].
  Ask of each instruction whether the agent would get the task wrong without it; where more rules
  stop helping, try removing some.

Where the sources disagree:

- **Emphasis.** Anthropic's authoring page suggests stronger wording such as "MUST filter" for a
  rule that was missed; its Claude Code page says emphasis makes current models over-apply a rule.
  The pages are undated, but the second describes emphasis as old advice, and these skills already
  follow it.
- **Descriptions.** Anthropic and Google ask for the third person, and Agent Skills for the
  imperative and a "pushy" description. Note 0011 settles it for these skills: descriptions that say
  to load the skill, and name plain tasks, loaded far more often in Claude Code.
- **Explicit-only skills.** Google's page does not mention `disable-model-invocation`, but
  Antigravity CLI 1.5.32 was observed to honour it (`running-agent-clis`' Antigravity reference).

## Dead ends

- One review said that Claude Code cuts descriptions at 250 characters, and proposed fitting every
  trigger and exclusion within that. The current page gives 1,536 and does not mention 250.
- One review said that OpenAI had reproduced the harm of broad descriptions on two models. The
  article names models but reports no test.
- One review said that the installer's Antigravity folder was not a documented one. It is, for the
  CLI only.
- Third-party articles on Anthropic's "new rules" for skills, found by search, disagree on model
  names and dates. Use the pages above.
- Summaries of long documentation pages made by a fetching tool missed or misplaced sections that
  the full text contains. Read to the end of the page before recording that it is silent.

## Open questions

- Whether each skill's unneeded text can be cut without loss, including on a strong model.
  `evaluate-agent-instructions` describes the test.
- Whether `agy` finds, invokes and reads the references of a skill linked only in
  `~/.agents/skills/`.
- Whether `securing-by-design` finds more than the model alone on harder designs or with a weaker
  model, which would argue for keeping it automatic (note 0012).
- Whether `review-pr-with-agents` finds more than Claude Code's own `/code-review`, which also
  reviews in a fresh context. The skill has no measured catch rate (note 0009).
- Whether one description can load a merged `writing-documentation` for formatting requests as often
  as `formatting-markdown` loads now.
- Whether Codex chooses these skills from their names alone. Codex was not installed here.

[anthropic]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[claude-code]: https://code.claude.com/docs/en/best-practices
[claude-code-skills]: https://code.claude.com/docs/en/skills
[opus]:
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6
[prompt-audit]:
  https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md
[uplift]:
  https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills
[openai-astra]: https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
[openai-skills]: https://learn.chatgpt.com/docs/build-skills
[openai-model]: https://developers.openai.com/api/docs/guides/latest-model
[antigravity]: https://antigravity.google/docs/skills/
[as-practices]: https://agentskills.io/skill-creation/best-practices
[as-evals]: https://agentskills.io/skill-creation/evaluating-skills
