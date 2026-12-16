# What a first output test shows for securing-by-design

**Confidence:** low. One model and harness (OpenCode 2.3.2 with `deepseek/deepseek-v4-pro`), two
small fixtures and three runs per arm, graded by the same model against an answer key, with two
grades checked by hand.

## Finding

On these fixtures, `securing-by-design` did not make reviews find more: with the skill and without
it, every run found every planted weakness but one, a missed JWT audience check in one run without
the skill. With this model, these fixtures cannot separate the arms on recall.

What the skill changed was the shape of the work. With it, every run on the service wrote a threat
model to `docs/threat-model.md` that passed the skill's own validator, and flagged 8 of the 12
weaknesses that a single control failing exposes, against 1 of 12 without it. It also cost about
eight times as much and took about seven times as long on the service, and gave fewer extra findings
and recommended actions. Neither arm stated a defence the project does not have.

## Evidence

The fixtures are in `test/evals/securing-by-design/`: `orders-api`, a Spring Boot 4 service with
five planted weaknesses (W1 to W5) and two correct choices (D1, D2), and `report-sharing`, a design
for sharing a personal-data report by link, with four weaknesses (R1 to R4) and one correct choice.
OpenCode `deepseek/deepseek-v4-pro` wrote both and their answer keys from a brief that required
entirely synthetic content; the fixtures were read in full and `orders-api`'s tests run before use.

All runs were on 2026-12-16, on Windows, through `running-agent-clis/scripts/run_agent.py`, each in
a fresh Git repository with an opaque name holding only the fixture, with OpenCode's user
configuration left out, shell and web access denied, and edits allowed only in the workspace. The
request was "Threat model this service and give me a prioritised action plan." for `orders-api`, and
"Review the design in docs/design.md for security and privacy risks, and say what should change
before it is built." for `report-sharing`; the skill arm added "Use the securing-by-design skill.".
The no-skill arm denied the skill with a `skill` permission rule, which hides it from the list and
refuses to load it. The skill arm allowed reads, and denied edits, in the skill's installed folder.
Every skill-arm run loaded the skill and read its references; no no-skill run did.

Each report, with any file the run wrote, was graded by a separate OpenCode run that saw the report
under a shuffled label, the answer key and the fixture, but not the arm.

| Fixture and arm            | Weaknesses found | Single points flagged | Correct choices reported as weaknesses | Extra findings (valid/invalid) | Actions (actionable/total) | Mean cost (USD) | Mean time (s) |
| -------------------------- | ---------------- | --------------------- | -------------------------------------- | ------------------------------ | -------------------------- | --------------- | ------------- |
| `orders-api`, skill        | 15/15            | 8/12                  | 0                                      | 12/0                           | 20/28                      | 0.146           | 444           |
| `orders-api`, no skill     | 14/15            | 1/12                  | 0                                      | 15/0                           | 24/30                      | 0.018           | 66            |
| `report-sharing`, skill    | 12/12            | 0/6                   | 1                                      | 9/1                            | 21/25                      | 0.031           | 108           |
| `report-sharing`, no skill | 12/12            | 1/6                   | 0                                      | 19/1                           | 33/42                      | 0.010           | 46            |

Single points are counted over the weaknesses whose key says one control failing exposes them: four
in `orders-api` and two in `report-sharing`, over three runs. The correct choice reported as a
weakness was `report-sharing`'s consent step, which one skill run called "arguably not informed
consent"; the key expects a review to accept it and suggest extending it. The miss was W2, the
unchecked JWT audience: that report called the issuer a placeholder instead. Both were checked
against the reports by hand.

Stage 1 cost USD 1.75 in all, including writing the fixtures, grading and the discarded runs below.

## Dead ends

- The first six skill-arm runs were refused every reference and template in the skill: the
  `external_directory` deny that keeps a run in its workspace also covered the installed skill's
  folder, so they ran on `SKILL.md` alone. They were discarded and rerun with reads allowed, and
  edits denied, in that folder only.

## Open questions

- Whether harder fixtures, with subtler weaknesses and more noise, separate the arms on recall, or
  whether this model finds such weaknesses unaided.
- Whether the single-point and threat-model differences hold on a second model, and whether they are
  worth the extra cost and time.
- Whether a grader from a different model family agrees with these grades.
