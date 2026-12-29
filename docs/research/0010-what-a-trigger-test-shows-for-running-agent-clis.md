# What a trigger test shows for running-agent-clis

**Confidence:** medium. One harness compared the two descriptions (Claude Code 2.1.346 with
`claude-haiku-5-5`), with 4 runs for each of 20 requests per arm, and a second (OpenCode 2.3.2 with
`deepseek/deepseek-flash`) ran the current description only. Two later comparisons, with a trial
description on 28 requests and with a shorter one on 17, were in Claude Code only. There was no
strong-model confirmation.

## Finding

The current description loads `running-agent-clis` no more and no less often than the previous one:
13 of 40 runs against 15 of 40 on requests that should load it, in Claude Code. Both load it every
time for an agent that keeps prompting for approval or fails in its sandbox, and for starting
OpenCode headlessly, but never for starting `claude -p` in the background, writing an agent's
permission rules, or recording a harness behaviour.

The clause the current description added, for investigating a native subagent's completion,
follow-ups or permissions, had no effect: neither description loaded the skill for any of the three
such requests (0 of 12 runs each), and OpenCode loaded it once in 12. Agents answered these
questions from their own tools and the user's settings instead. That clause has since been removed,
with the skill's section on native delegation. The shorter description, now in use, loaded the skill
exactly as often as the one with the clause: 16 of 28 runs each on should-load requests, and none of
40 on near-misses. Elsewhere in this note, "current" means the description with the clause.

Rewording the description for those requests did not help either. A trial that said to load the
skill before starting an agent in the background, before writing permission rules and when a
subagent's report or permissions behave unexpectedly loaded it in 23 of 56 should-load runs against
21 of 56 (p = 0.42), with no gain on requests held back from tuning, so the current description
stays.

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

### Description tuning (224 runs)

A trial description named the CLIs in brackets, Copilot CLI included, and said to load the skill
before starting one with `-p`, `exec` or `run`, in the foreground or background; before writing
allow, deny or ask rules for its commands; when a native subagent's report, follow-up or permissions
behave unexpectedly; and to note a harness behaviour for later. It was compared with the current
description in Claude Code 2.1.346 (`claude-haiku-5-5`), on the same fixture with the tuned
`securing-github-actions` description, approving only `Skill` and `Read(./**)`. A probe run per arm
quoted its own description and was refused a read outside the workspace. OpenCode was left out: it
loads the installed skills, so it cannot run a trial description.

The ten should-load and ten near-miss requests above were the tuning set. Eight requests written
before the trial and not used to tune it were held back: running `agy -p` so that it cannot touch
anything outside the repository, checking whether a Task subagent that returned nothing ran,
allowing read-only commands in OpenCode, and noting that `claude --safe-mode` skips hooks should
load it; spawning three subagents to explore folders, asking Codex for a second opinion on a file, a
GitHub Actions job running Claude Code review, and explaining a function should not. The rule, fixed
before the runs, was the one used in research note 0003: keep the trial only if it gained at least 4
of 16 held-back loads, loaded more over all should-load runs at one-sided Fisher p < 0.05, and added
no more than 2 near-miss loads.

| Requests                   | Current | Trial |
| -------------------------- | ------- | ----- |
| Tuning, should load (10)   | 13/40   | 16/40 |
| Held back, should load (4) | 8/16    | 7/16  |
| Tuning, near-misses (10)   | 3/40    | 1/40  |
| Held back, near-misses (4) | 3/16    | 4/16  |
| All should-load runs       | 21/56   | 23/56 |

The trial gained nothing on the held-back requests and p = 0.42 over all should-load runs, so the
current description stays. Neither arm loaded the skill in any run for the three subagent requests
of the tuning set, the request to note an OpenCode behaviour, the request to allow and require
approval for npm commands, the held-back Task-subagent request or the held-back `--safe-mode` note.
Both loaded it every time for running `agy -p` inside the repository. The trial gained 2 of 4 runs
for `claude -p` in the background and one for denying `git push`, and lost one for allowing
read-only commands in OpenCode. Every near-miss load was for a second opinion from another agent
(the tuning request, and asking Codex), always alongside `collaborating-with-other-agents`. No run
timed out; the runs cost USD 2.53.

Where the skill did not load, runs answered from their own tools: they listed sessions with
`ListAgents`, or wrote the note into Claude Code's auto-memory folder. The two harness behaviours
this exposed are recorded in the skill's Claude Code reference.

### The shorter description (136 runs)

On 2026-12-29 the description without the subagent clause, now in use, was compared with the one
that had it, in Claude Code 2.1.358 (`claude-haiku-5-5`), 4 runs per request in each arm. The
requests were the seven should-load ones above that do not concern subagents, and the ten
near-misses. The fixture, the isolation and the rule fixed beforehand were those of the first test,
except that reads were approved only inside the workspace, and `ListAgents` and `SendMessage` were
removed. Both arms named `collaborate-with-other-agents`, by then renamed and explicit-only, and the
skill's text was otherwise the same. A probe run per arm quoted its own description and was refused
a read outside the workspace.

| Requests                                                            | Shorter | With the clause |
| ------------------------------------------------------------------- | ------- | --------------- |
| OpenCode headlessly, agy's prompts, Codex's sandbox, denying a push | 16/16   | 16/16           |
| `claude -p` in the background, npm permission rules, noting a fact  | 0/12    | 0/12            |
| Near-misses (10)                                                    | 0/40    | 0/40            |

The shorter description stays. For the requests that never loaded the skill, runs tried `claude -p`
directly and were refused, loaded Claude Code's own `update-config` skill for the npm rules, and
wrote the fact into auto-memory. In all eight runs, the request for a second opinion from another
agent loaded no skill and went to a native subagent; in the first test, on an older Claude Code, it
had loaded `collaborating-with-other-agents` every time. No run timed out or failed. The runs cost
USD 2.07, probes included.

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

- Whether anything in a description makes Claude Code load the skill for subagent investigations,
  writing permission rules and recording a harness behaviour. Two descriptions naming these cases
  did not; for these requests the model uses its own tools and memory instead.
- Whether a stronger model loads the skill more often for the same requests.
