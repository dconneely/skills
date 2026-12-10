---
# Copy to skills/{name}/SKILL.md, replace verb-ing-object and every {placeholder}, and delete
# these comments.
# name: gerund for model-selectable skills; imperative for explicitly invoked skills.
# Match the directory name. Explicit-only skills also need disable-model-invocation: true and
# agents/openai.yaml with policy.allow_implicit_invocation: false.
name: verb-ing-object
# What the skill does, then each distinct case that loads it, one trigger per case. No summary
# of the steps. See references/writing-guidance.md in authoring-skills.
description: >-
  {What the skill does, in one sentence.} Use when {first distinct case}; when {second distinct
  case}. Not for {the nearest case it does not cover}.
# license and metadata: only when the skill copies or adapts another project's material. Use
# sourceURL for a copy or adaptedFrom for an adaptation, pinned to a commit.
license: "{SPDX identifier}"
metadata:
  adaptedFrom: "{URL pinned to a commit}"
  copyright: "{year} {holder, as the source states it}"
  modified: "{one sentence on what changed}"
---

# {Title In Title Case}

{One paragraph: what the agent achieves with this skill, and the standard the result must meet.}

## When to Use This Skill

- {A distinct case that should load the skill.}

## When Not to Use This Skill

- {The nearest case another skill or the agent's default handles.}

## Steps

1. {Action}. Done when {a condition the agent can check}.
2. {Action}. Done when {a condition the agent can check}.

## Gotchas

- {Behaviour the agent would get wrong without being told, and what to do instead.}

## References

- [{Reference title}](references/{file}.md) - read when {the condition that makes it relevant}.
