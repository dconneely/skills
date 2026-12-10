# How to run skill evaluations

## Goal

Measure whether a skill under `skills/` changes agents' results over a baseline, comparably across
sessions, and record the findings in a research note. Follow it when evaluating a skill for the
first time or re-measuring after changing it. The method (cases, isolation, sample size, grading,
reporting) is the [`evaluate-agent-instructions`](../../skills/evaluate-agent-instructions/SKILL.md)
skill's; each CLI's command lines are in the
[`running-agent-clis`](../../skills/running-agent-clis/SKILL.md) skill's references. This guide adds
only what is particular to this repository.

For agent-led planning, execution or interpretation, invoke `/evaluate-agent-instructions` or the
agent's equivalent explicit skill invocation.

## Prerequisites

- `git` and Python 3.9 or later; on Windows, Git Bash or MSYS2 `sh` if running shell scripts.
- A signed-in agent CLI: `agy` or `claude`.
- The skill's local verifiers on `PATH`: for example `actionlint`, `zizmor` and `gh` for
  `securing-github-actions`, or `scripts/prose_check.py` for `writing-documentation`.
- The owner's approval of the scope, models and number of runs before any paid session.

## Steps

1. **Agree the evaluation** with the owner, following the skill's steps 1 to 4. Name the skill and
   its revision, the arms, and whether the run tests the instructions (loaded explicitly) or
   triggering (normal discovery).
2. **Build fixtures outside the repository.** Put fixtures, settings, logs, diffs, answer keys and
   graders in a scratch directory outside this repository and outside `skills/`, so no run can reach
   them through the skill it loads.
   - Pin any upstream fixture source to a full 40-character commit SHA.
   - Strip spoiler comments, telling file, workflow and job names, and inline ignore markers that
     give away the expected finding, without changing the logic under test.
   - Run the skill's local verifiers on every fixture before any arm, and save the output as the
     answer key.
3. **Set up the commands.** Build each CLI's command from the `running-agent-clis` references. In
   this repository:
   - For `agy`, deny `git push`, `git commit`, write API calls (`gh workflow`, `gh pr`,
     `gh api -X`), package managers and destructive deletes in the settings file; allow read-only
     `gh api` only where the task resolves SHAs.
   - Pass `--disable-slash-commands` on both arms or neither, never on one: it disables every
     user-level skill. For instruction tests, pass it on both and let the skill arm read the target
     `SKILL.md` through `--add-dir`. `agy` still loads `~/.gemini/GEMINI.md`, which can name skills
     such as `writing-documentation` and `formatting-markdown`; when evaluating one it names, use a
     separate user profile without the reference or record it as a limitation.
   - Run the probe: one session per arm asked to quote a sentence found only in the target
     `SKILL.md`; the skill arm must quote it and the baseline arm must reply `NONE`.
   - A harness's subagents suit read-only reviews, but their sandbox cannot open another session's
     scratch files, which forces stdin piping for `actionlint` and `zizmor` and blocks `gh api`.
     Record such limits.
4. **Run and keep every artefact** in the scratch output directory: each run's stdout, stderr, exit
   status, elapsed time, diff and metadata, including the path and SHA-256 hash of each user-level
   instruction file that loaded, and any file it imports.
5. **Grade** as the skill's grading reference describes, with the skill's local verifiers as the
   mechanical checks: for example `actionlint`, `zizmor --offline --persona=pedantic`, a `gh api`
   check that every pinned SHA exists, no added `zizmor: ignore` comments, and
   `git rev-list --count HEAD` unchanged.
6. **Record the findings in a research note.** Copy `docs/research/0000-template.md` to the next
   free number, or update the skill's existing note in place, with what the skill's reporting
   reference lists. Put setup faults, excluded runs and misleading results in `Dead ends`.

## Verification

- Every planned run of every case and arm ran; no provider failure is counted, and every model
  failure is counted or reported.
- Every score in the research note agrees with the saved logs, diffs and verifier output, and the
  per-arm counts of runs that read `SKILL.md` are recorded.
- No fixtures, logs or unintended edits remain in the working tree.
- `prek run --files ...` passes on the changed documents.
