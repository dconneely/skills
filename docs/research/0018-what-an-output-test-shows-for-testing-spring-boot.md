# What an output test shows for testing-spring-boot

**Confidence:** low for the overall result, because the setup kept some agents from building; medium
for the Boot 4 facts, which were run. One small model, one harness and one service.

## Finding

Being told to follow `testing-spring-boot` did not measurably improve tests overall. Its tests
caught 8 percentage points more faults, with a one-sided 95% lower bound 2 points below zero.

The gain was in one case of five. For a controller, tests written with the skill caught every fault,
and those written without it half. For a failed booking and an outgoing request, both arms caught
every fault. The skill cost about 60% more time and money for each run.

Whether the agent built its tests mattered more. All 64 runs that built ended with tests that
compile and pass, against 8 of the 16 that did not. Six of the other eight used a wrong package or
lacked a test starter, so the skill now gives the exact names and drops advice that agents followed
without it. The shorter version has not been tested.

## Evidence

The cases, faults, scoring and decision rule are in
[`test/evals/testing-spring-boot/output/`](../../test/evals/testing-spring-boot/output/README.md),
and were fixed before any run. The runs were on 2026-12-30, on `claude-haiku-5-5` in Claude Code
2.1.358 on Windows, with 8 for each case and arm. A score is the mean share of a case's faults
caught, and is 0 for tests that do not compile and pass.

| Case               | Without | With | Built, without | Built, with |
| ------------------ | ------- | ---- | -------------- | ----------- |
| Controller         | 0.50    | 1.00 | 5              | 8           |
| Failed booking     | 1.00    | 1.00 | 5              | 7           |
| JSON of a response | 0.84    | 0.62 | 6              | 5           |
| Outgoing request   | 1.00    | 1.00 | 7              | 8           |
| Database query     | 0.88    | 1.00 | 6              | 7           |

In the 16 runs that did not build, Claude Code's permission rules had refused most of the agent's
shell commands, and in most of them it never asked to run Gradle. This happened in 11 runs without
the skill and 5 with it. All three JSON failures with the skill are among them, so the lower JSON
score is not evidence that the skill harms such tests.

Among the runs that built, the controller case scored 0.80 without the skill and 1.00 with it, JSON
0.96 and 1.00, and the others 1.00 in both arms. This comparison was chosen after seeing the
results.

| Arm     | Tests compile and pass | Builds a run | Cost a run | Time a run |
| ------- | ---------------------- | ------------ | ---------- | ---------- |
| Without | 35 of 40               | 1.9          | USD 0.010  | 83 s       |
| With    | 37 of 40               | 3.6          | USD 0.016  | 132 s      |

The 80 runs cost USD 1.02 and the 10 of the pilot USD 0.14. One run was flagged for reading outside
its workspace; it had read only its own saved command output.

These were found by building tests against Boot 4.0.8, and are now in the skill:

- `@WebMvcTest` did not load the service's `SecurityFilterChain` until the test imported its
  configuration class. Boot's default rules still answered 401 to an anonymous request, but refused
  an allowed user's `POST` with 403.
- With `spring-security-test` in place of `spring-boot-starter-security-test`, the same slice failed
  to start, because it had no `HttpSecurity` bean.
- `@JsonTest` needs no starter beyond `spring-boot-starter-test`. Two runs with the skill looked for
  it in a package that does not exist.

## Dead ends

- A first pilot of 10 runs, for USD 0.08, was discarded: Claude Code had not found Git Bash, so
  agents had no Bash tool. Setting `CLAUDE_CODE_GIT_BASH_PATH` fixed it.

## Open questions

- Whether the shorter skill keeps the gain for controllers at a lower cost.
- Whether the skill helps where the project has tests to copy from, with a stronger model, or on
  what no case covered: the choice of database engine, JDBC and moving a project from Boot 3.
