---
name: evaluate-agent-instructions
description: >-
  Design, run and interpret behavioural evaluations of agent instructions, including skills,
  instruction files and prompts. Invoke explicitly to plan or conduct an evaluation. Not for a
  structural review (use authoring-skills) or CLI mechanics (use running-agent-clis).
disable-model-invocation: true
---

# Evaluate Agent Instructions

Find out whether a piece of agent instructions changes what agents do, by running agents on
controlled tasks with it and without it, or with two versions of it, and grading what they produce.
The result is a claim the evidence supports, its uncertainty, and what was not tested. A layout,
spelling or secret-scan result is not evidence that instructions work, and a few good runs are not
evidence of reliability.

Start this procedure only when the user explicitly invokes this skill. Invoking it does not approve
a session budget: agree the evaluation scope and cost before any paid run.

## When to Use This Skill

- Testing whether a skill's description loads it for the requests it should, and not for others.
- Testing whether a skill, an instruction file or a template improves agents' results over a
  baseline, or whether a change to it helps, harms or makes no difference.
- Deciding whether a passage can be cut, by running without it.
- Planning how many runs a comparison needs, or reading the results of one.

## When Not to Use This Skill

- Checking a skill's structure, frontmatter or layout: use `authoring-skills`.
- The command lines, permissions and logs of a particular agent CLI: use `running-agent-clis`.
- Evaluating a model or an application for users, rather than instructions given to coding agents.

## Steps

1. Agree the question with the owner: the instructions under test, the claim (triggers, improves,
   changes, can be cut), the arms, the models and CLIs, the number of runs and the expected cost.
   Done when the owner has approved them. Every run is a paid model session: start none before
   approval, and none merely to complete a review.
2. Design the cases as in [designing cases](references/designing-cases.md). Done when each case has
   a prompt, its starting files, an expected result, its checks marked as mechanical or judgement,
   and a control where the behaviour must not happen; and a reference solution, or a good and a bad
   stub, shows that each check passes and fails when it should.
3. Set up the arms and isolation as in [Isolation](#isolation). Done when both arms differ only in
   the instructions under test, and a probe session per arm shows the instructions present in one
   arm and absent from the other.
4. Fix the sample size and the test before running, as in [statistics](references/statistics.md).
   Done when the number of runs per case and arm, and how they will be compared, are written down.
5. Run the arms interleaved (A, B, A, B), with each run's command built as `running-agent-clis`
   describes. Keep each run's log with tool calls, final answer, diff, exit status, elapsed time and
   metadata. Do not edit a shell script a run is using: `sh` reads it as it runs, so the run fails
   or runs the edited text. Done when every planned run has finished, or failed and been classified
   as a provider failure to rerun or a model failure to count.
6. Grade as in [grading](references/grading.md): mechanical checks first, then read every log and
   diff. Done when every run has a score you agree with, every run that reached material it should
   not have is excluded and recorded, and the number of runs per arm that read the instructions is
   known.
7. Analyse and report as in [reporting](references/reporting.md). Done when the report states the
   claim, the per-case results for both arms, the test used and its result, and what was not
   exercised.

## Isolation

A run that can see another run, the answer key or the grader measures that, not the instructions.

- Start every run from a fresh workspace with an opaque name: never `eval`, `skill`, `baseline` or a
  case ID in the path. A path that names an evaluation tells the model it is in one, and a shared
  parent lets it read sibling runs.
- Keep answer keys, graders, saved results and earlier evaluations outside every directory a run can
  reach, not in a parent or sibling. An agent's file tools can often read beyond what its shell is
  allowed to.
- Keep nothing used for grading inside the instructions under test, such as a skill's own directory:
  an agent that loads the skill can read it.
- Share nothing writable between runs: a tool install linked into every workspace, or a package or
  hook cache outside it (npm, pip, pre-commit), lets one run change every later run. Anything the
  setup leaves writable becomes part of the case.
- For edit tasks, start each workspace as a new Git repository with one commit, so unintended
  changes and commits can be checked mechanically, and earlier runs' history is not there to read.
- Leave out user-level configuration (instructions, skills, settings, MCP servers) where the CLI
  allows it, and record what loaded where it does not. It changes between days and machines, and a
  memory server can hand a run the user's stored notes.
- Compare instruction quality and triggering separately. To test instructions, give them to the
  agent explicitly in one arm and withhold them in the other, with every other loading mechanism the
  same in both. To test triggering, leave normal discovery on in both arms and let the agent find
  them. Test triggering first: instructions that never load cannot help.

## Models and Harnesses

- Run bulk sessions on a low-cost model and confirm the result on a strong one.
- Test on at least two models and, where possible, two harnesses: an instruction's effect depends on
  both, and can reverse between them.
- Where a strong model is already at the ceiling, or recovers from bad instructions on its own, a
  weaker model is where a change still shows.
- Rerun the baseline when a model or CLI version changes; results from different versions are not
  comparable. CLIs update themselves, even between two runs of one batch, so take each run's version
  from its own log or a `--version` in the same command, and compare before analysing.
- Record the exact model identifier and CLI version of every run. Choose current models from the
  CLI's own list rather than from memory.

## Existing Tools

Use a harness's own evaluation tool where it fits the question, rather than rebuilding it: for
example `claude plugin eval` for Claude Code plugins, and Anthropic's `skill-creator` for Claude
Code skill evaluations and description tuning. Check what each actually measures before relying on
it; a tool tied to one harness cannot show how instructions behave under another.

## References

- [Designing cases](references/designing-cases.md) - step 2: cases, controls, stubs, cutting a
  passage, example cases and trigger test sets.
- [Statistics](references/statistics.md) - step 4 and step 7: how many runs, which test, and what a
  difference means.
- [Grading](references/grading.md) - step 6: mechanical checks, model graders, reading logs, and
  checking for leaks.
- [Reporting](references/reporting.md) - step 7: findings against preferences, and the limits to
  state.
