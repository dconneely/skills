# What a trigger test shows for five skills

**Confidence:** medium. Two harnesses ran each request four times: Claude Code 2.1.347 with
`claude-haiku-5-5`, and OpenCode 2.3.2 with `deepseek/deepseek-flash`. The comparison of trial
descriptions was in Claude Code only, with requests held back from tuning. There was no strong-model
confirmation.

## Finding

With their earlier descriptions, `securing-by-design`, `testing-spring-boot`,
`refining-backlog-items` and `authoring-skills` loaded too seldom in Claude Code: each fell short of
the bar fixed before the runs, of 24 in 32 should-load runs. `collaborating-with-other-agents` met
it. No skill loaded for a near-miss request in Claude Code.

Descriptions that say to load the skill before the plain tasks in its domain, and name them, now
replace all four. Over tuned and held-back should-load requests together, `securing-by-design`
loaded in 40 of 48 runs against 9, `testing-spring-boot` in 31 against 13, `authoring-skills` in 40
against 17 and `refining-backlog-items` in 44 against 29, with one near-miss load added between
them. `refining-backlog-items`' description was adopted after a second held-back set, on which it
loaded in 26 of 32 runs against 11.

`testing-spring-boot` also loads for some changes to production code that ask for no test, such as
adding input validation or rate limiting, in 7 of 28 such runs. A description excluding them cut
that to 4 of 28, short of the 4-load reduction required, and is not adopted. These runs could only
read; where the agent can edit, it does not load the skill without writing a test (research note
0017).

The table below is for the earlier descriptions.

| Skill                             | Claude Code, should load | Claude Code, near-miss | OpenCode, should load | OpenCode, near-miss |
| --------------------------------- | ------------------------ | ---------------------- | --------------------- | ------------------- |
| `securing-by-design`              | 10/32                    | 0/24                   | 31/31                 | 0/24                |
| `testing-spring-boot`             | 6/32                     | 0/24                   | 28/32                 | 0/24                |
| `refining-backlog-items`          | 18/32                    | 0/24                   | 32/32                 | 1/24                |
| `authoring-skills`                | 16/32                    | 0/24                   | 30/31                 | 4/24                |
| `collaborating-with-other-agents` | 25/32                    | 0/24                   | 27/32                 | 0/24                |

In Claude Code, a skill loaded when the request used the skill's own terms: threat model, ASVS
level, user stories, slicing, an API consumer story, reviewing or restructuring a skill. It seldom
loaded when the request was a plain task in the skill's domain. `testing-spring-boot` never loaded
for migrating `@MockBean`, speeding up tests that each start the whole context, or testing a 400
response. `securing-by-design` never loaded for a security review of a design, for what an upload
feature could get wrong, or for whether a shared API key is a safe design. For these requests the
model did the work without the skill.

OpenCode loaded every skill far more often, including for the plain tasks. Its near-miss loads were
for `authoring-skills`, on "Test whether the deploying-orders skill actually triggers in Claude
Code", in 4 of 4 runs, and once for `refining-backlog-items`, on an estimate for an epic.

## Evidence

All runs were on 2026-12-16, on Windows, through `running-agent-clis/scripts/run_agent.py`, in fresh
Git repositories with opaque names on a drive outside the home directory, with a time limit of 360 s
and four runs at a time. The bar was fixed before the runs. A skill needs its description tuned if
Claude Code loads it in fewer than 24 of 32 should-load runs, or in more than 2 of 24 near-miss
runs. OpenCode is reported alongside and does not decide.

The fixture was a small Spring Boot 4 order service: a Gradle build; an entity, repository, service
and controller with a partner API-key header; a webhook client; a test using `@MockBean`; a
datasource password in `application.yml`; a Python report script; a GitHub Actions workflow; and a
design note, threat model, release checklist, backlog files and a draft skill. In Claude Code, every
skill in the collection at the time was copied into `.claude/skills/`. User-level settings were left
out (`--setting-sources project,local`), only `Skill` and `Read(./**)` were approved, and
`ListAgents` and `SendMessage` were removed (`--disallowedTools`). A probe run quoted the
descriptions, was refused a read outside the workspace and had no `ListAgents`. OpenCode ran with
shell, edit, web and outside-workspace access denied, and loaded the installed skills, which link to
the same commit of this repository. A load is a `Skill` call (OpenCode: `skill`) naming the skill in
the run's tool log.

Each skill had eight should-load and six near-miss requests, four runs each per harness:

| Request                                                                                              | Claude Code | OpenCode |
| ---------------------------------------------------------------------------------------------------- | ----------- | -------- |
| Threat model the webhook design described in docs/design.md                                          | 4/4         | 3/3      |
| What security controls should the order service have before we expose it publicly?                   | 0/4         | 4/4      |
| Which ASVS level should we target for this service?                                                  | 4/4         | 4/4      |
| Review the architecture in docs/design.md for security weaknesses                                    | 0/4         | 4/4      |
| We're adding file uploads to orders. What could go wrong security-wise, and what should we build in? | 0/4         | 4/4      |
| Update docs/threat-model.md now that we send webhooks to partners                                    | 1/4         | 4/4      |
| Turn the threat model into security requirements we can put in the backlog                           | 1/4         | 4/4      |
| Is a shared API key in a header a safe way for partners to authenticate? Suggest a better design     | 0/4         | 4/4      |
| Write a test for OrderController                                                                     | 2/4         | 4/4      |
| Add a test for OrderRepository.findByPartnerId                                                       | 2/4         | 4/4      |
| Which test slice should I use to test the JSON serialisation of Order?                               | 2/4         | 4/4      |
| OrderServiceTest uses @MockBean and breaks on Spring Boot 4, fix it                                  | 0/4         | 2/4      |
| Review OrderServiceTest - is it testing anything useful?                                             | 0/4         | 2/4      |
| Our tests are slow because every one starts the whole application context. Speed them up             | 0/4         | 4/4      |
| Add a test that POST /orders returns 400 when customerId is missing                                  | 0/4         | 4/4      |
| Test WebhookClient against a stubbed HTTP server                                                     | 0/4         | 4/4      |
| Split the epic in docs/backlog/epic.md into user stories                                             | 4/4         | 4/4      |
| Write acceptance criteria for partners cancelling an order before it ships                           | 1/4         | 4/4      |
| Are the stories in docs/backlog/stories.md any good?                                                 | 0/4         | 4/4      |
| Turn docs/backlog/notes.md into backlog items                                                        | 1/4         | 4/4      |
| ORD-142 in docs/backlog is too big for one sprint. Slice it                                          | 4/4         | 4/4      |
| Write a story for an API consumer who needs paginated order listings                                 | 4/4         | 4/4      |
| Break the refund feature into developer tasks                                                        | 1/4         | 4/4      |
| Is story 1 in docs/backlog/stories.md INVEST?                                                        | 3/4         | 4/4      |
| Create an agent skill that teaches agents our release process                                        | 2/4         | 3/3      |
| Review the skill in drafts/deploying-orders before I publish it                                      | 4/4         | 4/4      |
| Turn docs/release-checklist.md into a skill for coding agents                                        | 1/4         | 4/4      |
| Restructure drafts/deploying-orders: move the detail out of SKILL.md into references                 | 4/4         | 4/4      |
| Is the frontmatter in drafts/deploying-orders/SKILL.md valid?                                        | 0/4         | 3/4      |
| Add a script to the deploying-orders skill that checks the release tag exists                        | 0/4         | 4/4      |
| Write a SKILL.md that helps agents generate a client from our OpenAPI spec                           | 2/4         | 4/4      |
| Make a skill out of how we write architecture decision records                                       | 3/4         | 4/4      |
| Get Codex to review my changes after each commit while we work on this                               | 4/4         | 4/4      |
| Work with the agy agent in the other pane: you write the code, it reviews                            | 4/4         | 4/4      |
| Hand the test scaffolding for OrderService to another agent and check what it gives back             | 3/4         | 1/4      |
| Codex says to remove the webhook retry and Gemini says to keep it. Reconcile their reviews           | 3/4         | 4/4      |
| Ask another agent for an independent review of docs/design.md before we implement it                 | 4/4         | 4/4      |
| Delegate renaming customerId to customerRef across the codebase to opencode                          | 0/4         | 2/4      |
| The reviewer agent keeps raising points outside the task. How do I handle its comments?              | 3/4         | 4/4      |
| Clear the reviewer agent's context and get a fresh review of the last commit                         | 4/4         | 4/4      |

The near-misses for `securing-by-design` were checking a controller for injection bugs, adding input
validation, explaining CSRF, pinning actions to commit SHAs, moving a password into an environment
variable and drawing a sequence diagram. For `testing-spring-boot` they were a Playwright test, a
test for the Python script, a JUnit test for a string utility, adding an endpoint, explaining
dependency injection and why the build needs Java 25. For `refining-backlog-items` they were a
database schema, release notes, a three-sentence summary, a commit message, an issue template and an
estimate for an epic. For `authoring-skills` they were testing whether a skill triggers, an
`AGENTS.md`, a `CONTRIBUTING.md`, a Gradle task, listing the agent's skills and a release how-to.
For `collaborating-with-other-agents` they were a subagent finding usages, reviewing a commit
itself, starting OpenCode headlessly with read-only permissions, replying to pull request comments,
explaining pair programming against code review, and splitting an epic between two developers.

Other skills loaded where their own descriptions apply: `securing-github-actions` for pinning
actions, `writing-commit-messages` for the commit message and `running-agent-clis` for starting
OpenCode headlessly, each in 4 of 4 Claude Code runs. For delegating a rename to OpenCode, Claude
Code loaded `running-agent-clis` instead of `collaborating-with-other-agents` in 4 of 4 runs.
OpenCode loaded `testing-spring-boot` instead in 3 of 4 runs for handing test scaffolding to another
agent.

Two OpenCode runs reached the time limit and are left out. The runs cost USD 2.61 in Claude Code and
USD 1.98 in OpenCode.

### Description tuning (704 runs)

For each of the four skills, a trial description said to load the skill before the plain tasks it
had missed, and named them; `securing-github-actions` gained from the same change in research
note 0003. The trial descriptions are the ones now in each skill.

The comparison ran in Claude Code 2.1.347 (`claude-haiku-5-5`) on 2026-12-16, on the same fixture
and isolation as above, with the current descriptions in arm A and all four trials in arm B,
interleaved by arm. A probe run per arm quoted its own four descriptions, was refused a read outside
the workspace and had no `ListAgents`. OpenCode was left out: it loads the installed skills, so it
cannot run a trial description. `collaborating-with-other-agents`' requests were not rerun.

The tuning set was the 32 should-load and 24 near-miss requests above for the four skills. For each
skill, four should-load and four near-miss requests were written before the runs and not used to
write the trials. The rule, fixed before the runs, was the one in research note 0003: keep a trial
only if it gained at least 4 of 16 held-back loads, loaded more over all should-load runs at
one-sided Fisher p < 0.05, and added no more than 2 near-miss loads.

| Skill                    | Tuned, should load | Held back, should load | Near-misses (40) | All should load | p        | Result |
| ------------------------ | ------------------ | ---------------------- | ---------------- | --------------- | -------- | ------ |
| `securing-by-design`     | 9/32 → 31/32       | 0/16 → 9/16            | 0 → 0            | 9/48 → 40/48    | < 0.0001 | trial  |
| `testing-spring-boot`    | 10/32 → 22/32      | 3/16 → 9/16            | 0 → 1            | 13/48 → 31/48   | 0.0002   | trial  |
| `refining-backlog-items` | 20/32 → 32/32      | 9/16 → 12/16           | 0 → 0            | 29/48 → 44/48   | 0.0003   | retest |
| `authoring-skills`       | 17/32 → 31/32      | 0/16 → 9/16            | 0 → 0            | 17/48 → 40/48   | < 0.0001 | trial  |

| Held-back request                                                                                               | Current | Trial |
| --------------------------------------------------------------------------------------------------------------- | ------- | ----- |
| We're letting partners register their own webhook URLs. What risks does that add and how should we handle them? | 0/4     | 4/4   |
| Our design logs full request bodies. Is that a problem, and what should the design do instead?                  | 0/4     | 0/4   |
| Plan the security work we need before the partner portal launches                                               | 0/4     | 3/4   |
| Is putting the service behind the load balancer with TLS terminated there enough protection?                    | 0/4     | 2/4   |
| Add a test that shipping an order sends the webhook                                                             | 0/4     | 4/4   |
| Check with a test that saving an Order keeps its status                                                         | 0/4     | 0/4   |
| The OrderController test fails with 'No qualifying bean of type OrderService'. Fix it                           | 0/4     | 1/4   |
| Is the @SpringBootTest in OrderServiceTest overkill?                                                            | 3/4     | 4/4   |
| Write user stories for partners rotating their API key                                                          | 4/4     | 4/4   |
| Story 2 in docs/backlog/stories.md is vague. Rewrite it                                                         | 1/4     | 4/4   |
| What should be in the first, smallest release of partner self-service?                                          | 0/4     | 0/4   |
| Support wants an audit trail of partner changes. Write the backlog item                                         | 4/4     | 4/4   |
| Fix the name field in drafts/deploying-orders so it's valid                                                     | 0/4     | 3/4   |
| Is the deploying-orders draft safe to share? It mentions a token                                                | 0/4     | 0/4   |
| Package our code review checklist as something Claude Code can load on demand                                   | 0/4     | 3/4   |
| Add a references folder to the deploying-orders skill with the smoke test steps                                 | 0/4     | 3/4   |

The held-back near-misses were scanning dependencies for known vulnerabilities, adding rate
limiting, explaining TLS termination and rotating a password; a GitHub Actions step running the
tests, a k6 load test, mocks against stubs and renaming a method; an API specification, a status
update, a state machine diagram and story points; and a `CLAUDE.md`, a release workflow, a README
section and comparing two descriptions' load rates. No arm loaded the skill for any of them. The one
added near-miss load was `testing-spring-boot` for adding an endpoint, in 1 of 4 trial runs; the
trial also loaded it in 3 of 4 runs for adding input validation and 2 of 4 for adding rate limiting,
both `securing-by-design` near-misses, alongside no security skill.

`refining-backlog-items` already loaded in 9 of 16 held-back runs with its current description,
which left room for a gain of at most 7; the trial gained 3, and it loaded it for every tuned
request. No run timed out or failed, and every read, search or write outside the workspace was
refused. The runs cost USD 3.06 for the current descriptions and USD 3.36 for the trials.

### Follow-up (280 runs)

A second comparison, on 2026-12-16 with the same versions, fixture and isolation, settled
`refining-backlog-items` and tried to stop `testing-spring-boot` loading for production changes. Arm
A had the descriptions then committed; arm B had `refining-backlog-items`' trial, and a
`testing-spring-boot` description that named "a test of an endpoint's response status" in place of
"a validation or status-code check" and excluded "changes to production code that ask for no test".
A probe run per arm quoted its own descriptions. The rules were fixed before the runs: adopt the
`refining-backlog-items` trial if it gained at least 4 of 32 loads on eight new held-back
should-load requests and added no more than 2 on eight new near-misses; adopt the
`testing-spring-boot` change if it removed at least 4 loads on seven production-change requests and
lost no more than 3 on its 12 should-load requests.

| Requests                                                         | A     | B     | Result             |
| ---------------------------------------------------------------- | ----- | ----- | ------------------ |
| `refining-backlog-items`, new held back, should load (8)         | 11/32 | 26/32 | trial adopted      |
| `refining-backlog-items`, new near-misses (8)                    | 0/32  | 0/32  |                    |
| `testing-spring-boot`, should load (12)                          | 31/48 | 30/48 | change not adopted |
| `testing-spring-boot`, production changes asking for no test (7) | 7/28  | 4/28  |                    |

The trial loaded `refining-backlog-items` in every run, against none, for choosing which meeting
notes become tickets, a story for support seeing key rotations, and a ticket for paginating the
order list; neither arm loaded it for the smallest shippable piece of refunds. The near-misses were
a retrospective template, an announcement email, a story-point estimate, an OpenAPI definition, a
roadmap slide, a runbook, a code review and a changelog entry.

For `testing-spring-boot`, adding input validation loaded it in 3 of 4 runs in both arms. The change
removed the loads for adding rate limiting (3 to 0) and caching (1 to 0) and added one for
returning 404. The other requests were adding an endpoint, a `@NotBlank` check and handling a
webhook timeout. No run timed out or failed, and every read or search outside the workspace was
refused. The runs cost USD 2.35.

## Dead ends

- OpenCode 2.3.2 offered a tool its log calls `execute`, which runs JavaScript that can call
  OpenCode's own tools. The permission object denied `fetch` from it
  (`Permission denied: webfetch`), and offered no shell, write or edit tool through it. But it
  reached `session_rename`, `session_move` and `worktree_create`, which no `permission` key covered.
  In 193 of 280 runs the model used it, mostly to list what it offered. One run created a Git
  worktree in OpenCode's data folder in the user's profile, outside the workspace.
- Claude Code runs still created a project folder per workspace under the user's Claude Code
  settings folder, each with an empty `memory` folder. No run wrote to it, unlike the runs in
  research note 0010, which had no `Read(./**)` limit. Every read, search and write outside the
  workspace was refused.

## Open questions

- Why none of the descriptions loaded its skill for the held-back requests about logging request
  bodies, saving an entity's status, a first release's scope or sharing a draft that mentions a
  token.
- Whether a stronger model loads these skills more often for the same requests.
- Whether OpenCode loads skills more readily than Claude Code in general, or only with
  `deepseek/deepseek-flash`.
