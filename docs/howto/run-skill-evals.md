# How to run skill evaluations

## Goal

Measure whether a skill under `skills/` improves review or edit outcomes over a baseline so that
later runs remain comparable across agent sessions, and record the findings in a research note.
Follow this procedure when evaluating a skill for the first time or re-measuring after changing it.
General evaluation design principles live in
[`skills/authoring-skills/references/evaluation.md`](../../skills/authoring-skills/references/evaluation.md).

## Prerequisites

- `git` and Python 3.9 or later; on Windows, Git Bash or MSYS2 `sh` if running shell harnesses.
- A signed-in agent CLI: `agy` (list current identifiers with `agy models`) or `claude`. Use a
  lower-cost model (such as `gemini-3.8-flash-medium` on `agy` or `haiku` on `claude`) for bulk
  runs, and reserve stronger models for final validation.
- The skill's local verifiers on `PATH` (for example, `actionlint`, `zizmor` and `gh` for
  `securing-github-actions`; `scripts/ste_check.py` for `writing-ste`).
- Owner approval of the scope, model and run count before launching paid model sessions.

## Steps

1. **Fix the comparison and sample size.**

   Name the skill, its current commit SHA (`git rev-parse HEAD`), the two arms (skill vs baseline,
   or skill before vs after a change), and whether the run tests instruction quality (skill loaded
   explicitly) or automatic discovery (trigger prompt set through normal discovery).

   Choose runs per case to match the claim: 1 run per case for mechanical smoke checks, 3 per case
   to detect large directional shifts, or 15 sessions per case and arm on the same day to compare
   close rates. At n=15 per case and arm, a two-sided Fisher's exact test at p < 0.05 requires a gap
   of 5 to 7 sessions depending on the rates; no gap of 4 or fewer sessions is significant. Test
   each case on its own rather than pooling unlike cases into one Fisher's exact test, or use a
   stratified test (Cochran-Mantel-Haenszel) when combining cases. Interleave arms (A, B, A, B)
   rather than running all of one arm before the other, to control for time-of-day provider drift.

2. **Build isolated, sanitised fixtures and the answer key.**

   Place all fixtures, settings, logs and diffs in a scratch directory outside this repository and
   outside `skills/`.

   - Pin any upstream fixture source to a full 40-character commit SHA.
   - Anonymise filenames and strip spoiler comments, workflow/job names and inline ignore markers
     that would telegraph the expected finding, without altering the logic under test.
   - Run the mechanical verifiers on every fixture before starting any arm and save the output as
     the answer key. Store the answer key, grading scripts, saved run outputs (`out/`, diffs, logs,
     `results.json`) and any previous eval folders outside the run-workspace directory tree
     altogether (not in a parent or sibling directory): `--dangerously-skip-permissions` permits
     file tools to read any path the user can, and `--settings` deny rules govern shell commands
     rather than file reads.
   - Give each run an unshared temporary directory with an opaque name (never `eval`, `skill`,
     `baseline` or a case ID in the path) and remove each workspace after extracting its diff. A
     path such as `.../gha-eval-v2/runs/E2-skill-1` tells the model it is in an evaluation and lets
     it walk up to `..` and `../../out/` to read sibling runs and saved diffs.
   - For edit tasks, initialise a fresh Git repository per run with one initial commit so diffs and
     unintended commits are checkable mechanically.

3. **Configure safe, like-for-like CLI invocations.**

   Run both arms with the same model, CLI version, fixtures, tool access, prompt wording (except
   loading vs withholding the skill) and date, in a fresh context per run.

   - **`agy`:** invoke non-interactively with:

     ```sh
     agy --model MODEL --dangerously-skip-permissions --add-dir DIR \
       --settings FILE --output-format stream-json --print-timeout TIMEOUT \
       -p PROMPT </dev/null
     ```

     Use `--output-format stream-json` and save the NDJSON stream as the session log: default `text`
     output prints only the final answer, so file reads and tool calls leave no trace unless the
     model mentions them. With `stream-json`, each tool step is recorded in a `step_update` event
     (`tool_name` and `tool_info.parameters`), and the final answer sits in the `result` event's
     `response`. If using `text` output, state in the research note that leak checks cover only what
     the model chose to mention.

     Redirect stdin from `/dev/null` (`stdin=subprocess.DEVNULL` in Python, where child processes
     inherit an open stdin pipe) so `agy -p` does not block waiting for input. Set `TIMEOUT` from
     observed smoke-run durations (two to three times the slowest normal session, for example `900s`
     for longer Flash edit runs) so slow but normal sessions are not misclassified as model
     failures. Use Windows `D:/...` paths on Windows. Put deny rules in `FILE` rather than an allow
     list: an allow list aborts on the first refused command, whereas deny rules report the refusal
     to the model, and `agy`'s default sandbox on Windows prevents `sh` and external `gh api` calls
     from running. Deny `git push`, `git commit`, write API calls (`gh workflow`, `gh pr`,
     `gh api -X`), package managers and destructive deletes; allow read-only `gh api` only where the
     task requires SHA resolution.

     Do not pass `--disable-slash-commands` on the baseline arm alone: that disables every
     user-level skill and command on one arm only, confounding the comparison. For
     instruction-following evals, pass `--disable-slash-commands` on **both** arms and let the skill
     arm read the target `SKILL.md` explicitly via `--add-dir` (verified on `agy` 1.5.14: explicit
     file reads still succeed under `--disable-slash-commands`). Note that `agy` still loads
     `~/.gemini/GEMINI.md` regardless of flags; when evaluating a skill named in `GEMINI.md` (such
     as `writing-documentation`, `formatting-markdown` or `writing-ste`), either use a separate user
     profile without those references or record the effect as a limitation in the research note. For
     discovery/trigger evals, leave skill expansion enabled on both arms.

     Before the full eval, run one probe session per arm asking the agent to quote a sentence that
     appears only in the target `SKILL.md` (the skill arm must quote it and the baseline arm must
     reply `NONE`), and record the probe in the research note. Because the probe shows only that the
     skill arm _can_ read `SKILL.md` when asked directly, also verify actual reads per session from
     the `stream-json` tool events in Step 5.

   - **`claude`:** invoke non-interactively with:

     ```sh
     claude -p --model MODEL --setting-sources project,local \
       --disable-slash-commands --no-session-persistence \
       --permission-mode acceptEdits --permission-prompts none \
       --output-format stream-json --verbose --allowedTools TOOLS \
       --add-dir DIR -- PROMPT </dev/null
     ```

     Apply the same isolation flags to both arms. Under `-p`, `--output-format stream-json` requires
     `--verbose`, redirecting stdin from `/dev/null` skips a 3-second stdin wait warning, and `--`
     is required before `PROMPT` whenever variadic flags (`--allowedTools`, `--disallowedTools`,
     `--add-dir`) precede it so the prompt is not consumed as a flag value.
     `--setting-sources project,local --disable-slash-commands` omits `~/.claude/CLAUDE.md`, user
     settings, user plugins and all skills while keeping OAuth sign-in, and explicit `Read` calls
     under `--add-dir` still succeed (verified on `claude` 2.1.330). Do not use `--bare` on a
     subscription sign-in: it requires `ANTHROPIC_API_KEY` or `apiKeyHelper`. `claude` has no
     `--print-timeout` flag, so enforce the wall-clock timeout and process-tree kill in the harness.
     In `claude`'s `stream-json` log, tool calls appear as `tool_use` content blocks inside
     `assistant` events (`name` and `input`), and the final answer and cost sit in the `result`
     event (`result` and `total_cost_usd`). Run the same pre-eval probe before relying on
     project-level skill discovery.

   - **Subagent sessions:** suitable for read-only reviews whose tools run inside the sandbox, but
     note that each subagent's sandbox cannot open files under another session's scratch directory
     (forcing stdin piping for `actionlint` / `zizmor` and blocking `gh api`). Record any sandbox
     limit in the research note.

4. **Run both arms and keep every artefact.**

   Run sequentially or with low concurrency on Windows (at most 3-4 concurrent shell-heavy sessions;
   6 concurrent runs timed out PowerShell tools in `doc-kit`'s runs). Save each run's stdout,
   stderr, exit code, wall time, `git diff` and run metadata (UTC date, CLI version, model, timeout,
   skill commit SHA, and the path and SHA-256 hash of each active user-level instruction file and
   any file it imports) into the scratch output directory.

   Separate transient provider failures (capacity, rate limits) from model-induced timeouts or
   loops: exclude and rerun provider errors, but count model-induced timeouts as failures (or report
   both completion rate and conditional pass rate) and record recurring hangs under `Dead ends`.
   When a session times out, stop the whole process tree (`taskkill /T /F /PID <pid>` on Windows;
   `start_new_session=True` and `os.killpg` on Unix): Python's `subprocess.run(..., timeout=...)`
   terminates only the direct child and can leave hung tool subprocesses running.

5. **Score mechanically, then read every log and diff.**

   Run automated checks over every output directory (for example, `actionlint`,
   `zizmor --offline --persona=pedantic`, `gh api` verification that every pinned SHA exists, zero
   added `zizmor: ignore` suppressions, and `git rev-list --count HEAD` unchanged). Over the saved
   `stream-json` tool events (`tool_info.parameters` on `agy`; `tool_use.input` on `claude`) and
   diffs:

   - check that no session read, listed or mentioned the answer-key, grader, `out/` directory,
     sibling run workspaces or any path outside its own workspace and the target skill directory.
     Invalidate any tainted session, exclude it from clean counts and record it under `Dead ends`;
   - count per arm how many sessions actually read the target `SKILL.md` (every skill-arm session
     should, and no baseline-arm session should). Treat a skill-arm session that skipped reading
     `SKILL.md` as a prompt or setup finding rather than a skill result.

   Score each session's answer from the `result` event (`response` on `agy`; `result` on `claude`),
   reading every response and diff by hand for semantic fidelity, false positives on neutral
   controls and severity calibration. Where a heuristic score disagrees with your reading of the
   log, use your reading and fix the scorer.

6. **Record the findings in a research note.**

   Copy `docs/research/0000-template.md` to the next free `docs/research/NNNN-<question>.md` (or
   update the skill's existing note in place). In `Evidence`, record the date, the skill revision (a
   label such as v1 or v2 where several were evaluated, and either what changed it or that it is
   identical to another, so a reader can tell it apart without a commit ID), agent CLI and version,
   model, exact flags, timeout, pre-eval probe result, per-arm `SKILL.md` read counts, fixture
   source and pinned SHA, and per-case results for both arms. Put setup pitfalls, invalid runs and
   misleading results in `Dead ends`.

## Verification

- Every planned `(case, arm)` ran; no provider failure is counted, and every model-induced timeout
  is counted as failing or reported.
- Every score in the research note matches the saved logs, diffs and mechanical grader output, no
  counted session's tool events or diff access paths outside its own workspace and the target skill
  directory, and per-arm `SKILL.md` read counts are recorded.
- No fixtures, logs or unintended edits remain inside the repository working tree.
- `prek run --files ...`, which includes doc-kit's checks, passes on the updated docs.
