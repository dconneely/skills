# Evaluation of the tests written with testing-spring-boot

Whether `testing-spring-boot` makes an agent write better tests. This is the design, fixed before
any run of it. The results are in research note 0018.

## Question

An agent changing production code wrote tests every time but seldom loaded the skill first (research
note 0017). That matters only if the skill improves the tests. So: do tests written with the skill
find more faults in the code than tests written without it?

## Design

Each run gets a new repository holding `parcels`, a synthetic Spring Boot 4 service with no tests to
copy from, and one request from [`cases.json`](cases.json). It is told nothing about faults. In the
`skill` arm the request starts by telling the agent to read and follow the skill; in `none` it does
not, and no skill can be loaded in either. Whether the skill loads by itself is a separate question.

| Case         | What is tested                       | What a plausible test can miss                                                                |
| ------------ | ------------------------------------ | --------------------------------------------------------------------------------------------- |
| `web`        | a controller with validation         | a web slice leaves out the service's own security rules, and Boot's default still answers 401 |
| `commit`     | nothing changes when a booking fails | mocks, or a test that rolls back itself, cannot show that the service does                    |
| `json`       | the JSON of a response               | a mapper that the test makes does not have the application's settings                         |
| `client`     | an outgoing request                  | a stubbed client never sends one                                                              |
| `repository` | a query with a boundary and an order | one saved row shows neither                                                                   |

The build has only the general test starter, so a slice needs Boot 4's starter for its technology.

The agent can edit files and run `./gradlew`, which builds a copy of the repository in a container
with no network. It cannot change that script or run anything else. Scoring uses the same image.

| Stage   | Runs                       | Model              |
| ------- | -------------------------- | ------------------ |
| `pilot` | 10: 1 of each case and arm | `claude-haiku-5-5` |
| `main`  | 80: 8 of each case and arm | `claude-haiku-5-5` |

The pilot's results are not used. The first pilot was discarded: its agents had no Bash tool, so
none could build. `check` and `report` now look for that tool.

## Scoring

All of it is mechanical. A run's tests and build file are laid over the untouched service. They
count only if they compile, pass and include at least one test. They are then run against 20 faulty
versions of the service, 2 to 6 for each case. A fault is caught when a test fails on it. A run's
score is the share of its case's faults caught, and 0 if its tests do not count.

`answers/` holds a good and a weak test for each case. The good ones catch every fault; the weak
ones compile and pass, and catch at most one.

## Decision rule

The measure is the mean over the five cases of the difference in score, `skill` less `none`, with a
one-sided 95% lower bound.

- **Above zero:** the skill improves the tests and stays. Making it load more often is then worth
  testing.
- **Not above zero, and `none` scores at least 95%:** the cases are too easy to tell. The owner
  decides whether harder ones are worth their cost.
- **Not above zero otherwise:** no improvement is shown. The owner decides whether to shorten the
  skill or remove it.

Whether the tests compile and pass, the number of builds, the cost and the time are reported, and
decide nothing. Changed production code is reported and is not scored, because a request for tests
does not ask for it.

## Running it

`python evaluate.py check` builds the image, scores the reference tests and costs nothing. It needs
Docker, and the network the first time. `run` starts paid sessions and needs the owner's approval
first; `score` and `report` are free. Keep the working directory outside the repository and the home
directory.
