# How to run skill evaluations

## Goal

Measure whether a skill under `skills/` improves review or edit outcomes over a baseline so
that later runs remain comparable across agent sessions, and record the findings in a research note.
Follow this procedure when evaluating a skill for the first time or re-measuring after changing it.
General evaluation design principles live in
[`skills/authoring-skills/references/evaluation.md`](../../skills/authoring-skills/references/evaluation.md).

## Prerequisites

- `git` and Python 3.9 or later; on Windows, Git Bash or MSYS2 `sh` if running shell harnesses.
- A signed-in agent CLI: `agy` (prefer `gemini-3.8-flash-medium` for routine evals) or `claude`
  (prefer Haiku, such as `claude-haiku-5-5`).
- The skill's local verifiers on `PATH` (for example, `actionlint`, `zizmor` and `gh` for
  `securing-github-actions`; `scripts/ste_check.py` for `writing-ste`).
- Owner approval of the scope, model and run count before launching paid model sessions.

## Steps

1. **Fix the comparison and sample size.**

   Name the skill, its current commit SHA (`git rev-parse HEAD`), the two arms (skill vs baseline,
   or skill before vs after a change), and whether the run tests instruction quality (skill loaded
   explicitly) or automatic discovery (trigger prompt set through normal discovery).

   Choose runs per case to match the claim: 1 run per case for mechanical smoke checks, 3 per case
   to detect large directional shifts, or 15 per arm on the same day to compare close rates. At n=15
   per arm, a two-sided Fisher's exact test at p < 0.05 requires a gap of 5 to 7 sessions depending
   on the rates; no gap of 4 or fewer sessions is significant. Interleave arms (A, B, A, B) rather
   than running all of one arm before the other, to control for time-of-day provider drift.

2. **Build isolated, sanitised fixtures and the answer key.**

   Place all fixtures, settings, logs and diffs in a scratch directory outside this repository and
   outside `skills/`.

   - Pin any upstream fixture source to a full 40-character commit SHA.
   - Anonymise filenames and strip spoiler comments, workflow/job names and inline ignore markers
     that would telegraph the expected finding, without altering the logic under test.
   - Run the mechanical verifiers on every fixture before starting any arm and save the output as
     the answer key. Store the answer key and grading scripts in a separate directory tree outside
     the evaluated run workspaces so sessions cannot inspect them.
   - For edit tasks, initialise a fresh Git repository per `(case, arm)` with one initial commit so
     diffs and unintended commits are checkable mechanically.

3. **Configure safe, like-for-like CLI invocations.**

   Run both arms with the same model, CLI version, fixtures, tool access, prompt wording (except
   loading vs withholding the skill) and date, in a fresh context per run.

   - **`agy`:** invoke non-interactively with:

     ```sh
     agy --model MODEL --dangerously-skip-permissions --add-dir DIR \
       --settings FILE --print-timeout 300s -p PROMPT </dev/null
     ```

     Redirect stdin from `/dev/null` (`stdin=subprocess.DEVNULL` in Python, where child processes
     inherit an open stdin pipe) so `agy -p` does not block waiting for input. Use Windows `D:/...`
     paths on Windows. Put deny rules in `FILE` rather than an allow list: an allow list aborts on
     the first refused command, whereas deny rules report the refusal to the model, and `agy`'s
     default sandbox on Windows prevents `sh` and external `gh api` calls from running. Deny
     `git push`, `git commit`, write API calls (`gh workflow`, `gh pr`, `gh api -X`), package
     managers and destructive deletes; allow read-only `gh api` only where the task requires SHA
     resolution.

     Do not pass `--disable-slash-commands` on the baseline arm alone: that disables every
     user-level skill and command on one arm only, confounding the comparison. For
     instruction-following evals (where the skill arm loads `SKILL.md` explicitly via `--add-dir`),
     pass `--disable-slash-commands` on **both** arms so they differ only in the skill under test,
     or run both arms in a configuration with no user-level skills; if the arms differ in user-level
     skills, state that confound in the research note. For discovery/trigger evals, leave skill
     expansion enabled on both arms.

   - **`claude`:** pass `-p --permission-mode acceptEdits --model MODEL` with explicit tool rules,
     and note that user-level instructions and skills load by default unless isolated.
   - **Subagent sessions:** suitable for read-only reviews whose tools run inside the sandbox, but
     note that each subagent's sandbox cannot open files under another session's scratch directory
     (forcing stdin piping for `actionlint` / `zizmor` and blocking `gh api`). Record any sandbox
     limit in the research note.

4. **Run both arms and keep every artefact.**

   Run sequentially or with low concurrency on Windows (at most 3 concurrent shell-heavy sessions)
   to avoid tool timeouts. Save each run's stdout, stderr, exit code, wall time, `git diff` and run
   metadata (UTC date, CLI version, model, skill commit SHA and active user-level instruction files)
   into the scratch output directory.

   Separate transient provider failures (capacity, rate limits) from model-induced timeouts or
   loops: exclude and rerun provider errors, but count model-induced timeouts as failures (or report
   both completion rate and conditional pass rate) and record recurring hangs under `Dead ends`.
   When a session times out, stop the whole process tree (`taskkill /T /F /PID <pid>` on Windows;
   `start_new_session=True` and `os.killpg` on Unix): Python's `subprocess.run(..., timeout=...)`
   terminates only the direct child and can leave hung tool subprocesses running.

5. **Score mechanically, then read every log and diff.**

   Run automated checks over every output directory (for example, `actionlint`,
   `zizmor --offline --persona=pedantic`, `gh api` verification that every pinned SHA exists, zero
   added `zizmor: ignore` suppressions, and `git rev-list --count HEAD` unchanged).

   Read every saved response and diff by hand to check semantic fidelity, false positives on neutral
   controls, severity calibration and whether the baseline arm leaked any skill file. Where a
   heuristic score disagrees with your reading of the log, use your reading and fix the scorer.

6. **Record the findings in a research note.**

   Copy `docs/research/0000-template.md` to the next free `docs/research/NNNN-<question>.md` (or
   update the skill's existing note in place). In `Evidence`, record the date, skill commit SHA,
   agent CLI and version, model, exact flags, fixture source and pinned SHA, and per-case results
   for both arms. Put setup pitfalls, invalid runs and misleading results in `Dead ends`.

## Verification

- Every planned `(case, arm)` completed without an `ERROR` exit or unrecorded sandbox block.
- Every score in the research note matches the saved logs, diffs and mechanical grader output.
- No fixtures, logs or unintended edits remain inside the repository working tree.
- `doc-kit-check.sh` (from a local `doc-kit` clone) and `prek run --files ...`
  pass on the updated docs.
