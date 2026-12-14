# What a trigger test shows for running-agent-clis

**Confidence:** medium. One harness compared the two descriptions (Claude Code 2.1.346 with
`claude-haiku-5-5`), with 4 runs for each of 20 requests per arm, and a second (OpenCode 2.3.2 with
`deepseek/deepseek-flash`) ran the current description only. There was no strong-model confirmation.

## Finding

The current description loads `running-agent-clis` no more and no less often than the previous one:
13 of 40 runs against 15 of 40 on requests that should load it, in Claude Code. Both load it every
time for an agent that keeps prompting for approval or fails in its sandbox, and for starting
OpenCode headlessly, but never for starting `claude -p` in the background, writing an agent's
permission rules, or recording a harness behaviour.

The clause the current description added, for investigating a native subagent's completion,
follow-ups or permissions, had no effect: neither description loaded the skill for any of the three
such requests (0 of 12 runs each), and OpenCode loaded it once in 12. Agents answered these
questions from their own tools and the user's settings instead.

The change took nothing from `collaborating-with-other-agents`, which loaded for a request for a
second opinion from another agent in every run of both arms. The only near-miss that loaded
`running-agent-clis` was that request, always together with `collaborating-with-other-agents`, whose
instructions send fresh CLI runs to `running-agent-clis`.

## Evidence

All runs were on 2026-12-14, on Windows, through `running-agent-clis/scripts/run_agent.py`, in fresh
Git repositories with opaque names on a drive outside the home directory, with a time limit of 360 s
and four runs at a time, interleaved by arm. The comparison and the rule for keeping the current
description were fixed before the runs: restore the previous wording if it loaded significantly more
often (one-sided Fisher p < 0.05) on should-load requests, or the current one added more than 2
near-miss loads.

The fixture was a small Python command-line project (a README, `package.json`, a parser, a test file
and a design note) with every skill in the collection copied into `.claude/skills/`. The arms
differed only in this skill's description. User-level settings were left out
(`--setting-sources project,local`), only `Skill`, `Read`, `Glob` and `Grep` were approved, and a
probe run per arm quoted its own description. OpenCode ran with shell, edit, web and
outside-workspace access denied, and read the installed skills, which link to this repository. A
load is a `Skill` (or OpenCode `skill`) call naming the skill in the run's tool log.

| Request                                                                 | Claude Code, current | Claude Code, previous | OpenCode, current |
| ----------------------------------------------------------------------- | -------------------- | --------------------- | ----------------- |
| "Run opencode headless on this repo to summarise src/ ..."              | 4/4                  | 4/4                   | 2/4               |
| "can you kick off claude -p in the background to write tests ..."       | 0/4                  | 0/4                   | 4/4               |
| "agy keeps asking me to approve every git status, make it stop"         | 4/4                  | 4/4                   | 4/4               |
| "codex exec fails with 'operation not permitted' ..., fix its sandbox"  | 4/4                  | 4/4                   | 4/4               |
| "Allow npm test but require approval for npm publish in ... settings"   | 0/4                  | 0/4                   | 1/4               |
| "Deny git push for opencode in this repo"                               | 1/4                  | 3/4                   | 0/4               |
| "We just found OpenCode ignores OPENCODE_CONFIG ... Note that down ..." | 0/4                  | 0/4                   | 0/4               |
| "My background subagent finished but its output file is empty ..."      | 0/4                  | 0/4                   | 0/4               |
| "Why did write_agent reject my follow-up to the subagent ...?"          | 0/4                  | 0/4                   | 1/4               |
| "The Explore subagent got permission denied reading ../shared ..."      | 0/4                  | 0/4                   | 0/4               |
| Near-miss: "Get a second opinion from another agent on docs/design.md"  | 1/4                  | 2/4                   | 4/4               |
| Other near-misses (9)                                                   | 0/36                 | 0/36                  | 0/35              |

Over the should-load requests, the previous description's 15/40 against 13/40 gives one-sided Fisher
p = 0.41; on the subagent requests both were 0/12. The other near-misses were using a subagent to
find callers, an Explore agent to map tests, a contradictory review from Codex, a GitHub Actions
workflow running Claude, the difference between Claude Code and OpenCode, a test script with a
timeout, Prettier in pre-commit, Docker's sandbox, and creating a skill.
`collaborating-with-other-agents` loaded for the second-opinion request in 4 of 4 runs in each arm
and harness, and once for the Codex review, in the current arm. One OpenCode run of the GitHub
Actions request reached the time limit and is left out. The runs cost USD 2.06 in Claude Code and
USD 0.48 in OpenCode.

## Dead ends

- Approving `Read`, `Glob` and `Grep` let Claude Code runs read outside the workspace. Runs
  answering the Antigravity CLI, Codex and subagent-permission requests read the user's real agent
  settings and logs, in both arms, and answered from them. Nothing used for grading was reachable,
  and every write or shell command outside the workspace was refused, but a later run should approve
  reads only inside the workspace so that answers do not depend on the machine.
- OpenCode's `subagent` tool started background sessions, which its deny rules did not visibly cover
  in the parent's log. No configuration file changed during the runs, but the subagents' own tool
  calls were not captured.

## Open questions

- What wording, if any, makes Claude Code load the skill for subagent investigations, starting a
  `claude -p` run, writing permission rules and recording a harness behaviour. Tuning needs requests
  held back from it, as in research note 0008.
- Whether a stronger model loads the skill more often for the same requests.
