# Specification

Requirement keywords - MUST, MUST NOT, SHOULD, SHOULD NOT, MAY - are used as defined in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119). Use them for requirement strength; do not use
them decoratively.

## 1. Scope

What a skill in this repository is, and the rules every skill here keeps. What each skill does is in
its own `SKILL.md`, not here. Installing the skills is not yet covered: there is no installer.

## 2. Terms

A **skill** is a directory under `skills/` holding a `SKILL.md` and any scripts, references, assets
and templates it uses. An **adapted** skill copies or adapts a third party's material.

## 3. Behaviour

- Each skill MUST follow the [Agent Skills](https://agentskills.io) format, so that one copy serves
  every agent that reads it. A skill that only one agent could use does not belong here.
- A skill's scripts MUST run on Windows, macOS and Linux.
- An adapted skill MUST carry its sources' terms in its own `LICENCE`, and each copied or adapted
  file MUST say where it came from (`AGENTS.md`).

## 4. Interfaces

Each skill's `SKILL.md` front matter is its interface: its `name` and `description` decide when an
agent loads it. The format is the [Agent Skills specification](https://agentskills.io).

## 5. Deliberately unspecified

The wording of a skill's instructions and of its scripts' output MAY change in any release.
