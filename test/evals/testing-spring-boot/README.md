# Evaluation of when testing-spring-boot loads

Whether `testing-spring-boot` loads for changes to production code because it is needed. This is the
design, fixed before any run of it. The results are in research note 0017, and the description was
kept.

## Question

The skill loaded in 7 of 28 runs of requests to change production code, mostly for adding input
validation, and two descriptions did not prevent it (research note 0011). Those runs could only
read, and the request asked for no test, so each load was counted as unwanted. But an agent that
adds validation may go on to write a test for it, and the skill says to load it before writing any
test. So first: when the skill loads for such a request, does the agent write a test?

## Design

Each run gets a new repository holding the `orders-api` service, shared with the `threat-model`
evaluation, and every skill in this collection, with normal discovery. It can load skills, and read
and edit files there. It has no shell, so it cannot run a build. User-level settings are left out.

[`requests.json`](requests.json) has eight requests to change production code, none of which
mentions tests, and two that ask for a test. The production requests run in three arms:

- `current`: every skill, and the request as it is.
- `absent`: the same without `testing-spring-boot`, to show whether the agent writes tests anyway.
- `told`: every skill, and the request with a sentence saying that the user will do the tests, so
  that every load is unneeded unless the agent writes one regardless.

The two that ask for a test run only in `current`. They show that the skill can load in this setup.

| Stage   | Runs                                                               |
| ------- | ------------------------------------------------------------------ |
| `pilot` | 7: two production requests in each arm, and one asking for a test  |
| `main`  | 104: 4 of each production request and arm, 4 of each other request |

Both use `claude-haiku-5-5`, as the earlier test did. The pilot's results are not used.

## Measures

All are mechanical. A run loaded the skill if its log has a `Skill` call naming it that succeeded.
It wrote a test if a file under `src/test/` differs afterwards. A load is unneeded if the run wrote
no test, and missed if the run wrote one without loading the skill.

## Decision rule

- If the skill does not load in at least 4 of the 8 runs that ask for a test, the setup is at fault
  and nothing is decided.
- If fewer than 4 of 32 runs have an unneeded load in both `current` and `told`, the loads are
  right, and the description stays. Four is the reduction that the earlier test required, so with
  fewer there is nothing left to gain.
- Otherwise the unneeded loads show which requests draw them. A second stage is then designed, with
  a new description, and compares it on requests held back from writing it.
- If more runs write a test in `current` than in `absent`, by a one-sided Fisher test at 5%, the
  skill adds work that nobody asked for. That is reported to the owner whatever the first result.

Missed loads are reported, and decide nothing.

## Running it

`python evaluate.py check` tests the requests, the measures and the rule with a stand-in for the
agent, and costs nothing. `run` starts paid sessions and needs the owner's approval first. Keep the
working directory outside the repository and the home directory.
