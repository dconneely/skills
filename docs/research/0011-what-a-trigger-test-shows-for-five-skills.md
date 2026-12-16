# What a trigger test shows for five skills

**Confidence:** medium. Two harnesses ran each request four times: Claude Code 2.1.347 with
`claude-haiku-5-5`, and OpenCode 2.3.2 with `deepseek/deepseek-flash`. There was no strong-model
confirmation, and each skill's description was tested as committed, with no comparison arm.

## Finding

In Claude Code, `securing-by-design`, `testing-spring-boot`, `refining-backlog-items` and
`authoring-skills` load too seldom. Each falls short of the bar fixed before the runs, of 24 in 32
should-load runs. `collaborating-with-other-agents` meets it. No skill loaded for a near-miss
request in Claude Code.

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

- Whether descriptions naming the plain tasks above load the four skills in Claude Code without
  adding near-miss loads. Research note 0003 found such a change for `securing-github-actions`;
  research note 0010 found none for `running-agent-clis`.
- Whether a stronger model loads these skills more often for the same requests.
- Whether OpenCode loads skills more readily than Claude Code in general, or only with
  `deepseek/deepseek-flash`.
