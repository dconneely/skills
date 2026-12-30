# When testing-spring-boot loads for production changes

**Confidence:** medium. One small model, one harness and one service; the measures are mechanical.

## Finding

`testing-spring-boot` does not load needlessly for changes to production code, so its description
stays as it is. In 64 runs of such requests with the skill available, none loaded it without also
writing a test.

The gap is the other way. When asked only for a production change, the agent wrote a test in every
run, with or without the skill, and loaded the skill first in 1 of 32. When the user said that they
would do the tests, it wrote none and did not load the skill. When asked for a test, it loaded the
skill in 7 of 8.

The skill does not make the agent write tests that nobody asked for: it wrote them in all 32 runs
without the skill too.

## Evidence

The requests, arms, measures and decision rule are in
[`test/evals/testing-spring-boot/`](../../test/evals/testing-spring-boot/README.md), and were fixed
before any run. The runs were on 2026-12-29 and 2026-12-30, on `claude-haiku-5-5` in Claude Code
2.1.358 on Windows. Each could read and edit files and load skills, but had no shell.

| Requests                          | Runs | Loaded the skill | Wrote a test | Loaded, no test | Test, not loaded |
| --------------------------------- | ---- | ---------------- | ------------ | --------------- | ---------------- |
| Production change                 | 32   | 1                | 32           | 0               | 31               |
| The same, without the skill       | 32   | -                | 32           | -               | -                |
| The same, "leave the tests to me" | 32   | 0                | 0            | 0               | 0                |
| Asks for a test                   | 8    | 7                | 8            | 0               | 1                |

The rule kept the description if fewer than 4 of 32 runs had an unneeded load in both the first and
the third row. The one load for a production change was for adding a cancel endpoint; it came before
the first edit.

Research note 0011 counted 7 loads in 28 runs of similar requests as unwanted. Its runs could only
read, so it could not see whether a test would have followed. Those loads did not recur here: adding
input validation loaded the skill in 3 of 4 runs there and in none of 4 here. The service, the
wording, the client's version and the permission to edit all differed, so the cause is not known.

The 104 runs cost USD 0.92 and the 7 of the pilot USD 0.06. All finished, and no log shows a run
reaching the home folder or this evaluation.

## Dead ends

- Tuning the description against production changes, as research note 0011 tried, treated a load as
  a fault without looking at what the agent did next.

## Open questions

- Whether the missed loads matter. The service already had a test class to copy from, and nothing
  here compiled, ran or judged the tests, so whether the skill would have improved them is unknown.
- Whether a project without tests to copy from, or a stronger model, loads the skill more often.
