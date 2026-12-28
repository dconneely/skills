# What a first output test shows for securing-by-design

**Confidence:** low. One agent CLI (OpenCode 2.3.2) and one requested model,
`deepseek/deepseek-v4-pro`; OpenCode records only the model requested, and DeepSeek may serve that
name from another model. Four small fixtures and three runs per arm, graded by the same model
against an answer key, with a few grades checked by hand.

## Finding

On these fixtures, `securing-by-design` did not make reviews find more: with the skill and without
it, every run found every planted weakness but one, a missed JWT audience check in one run without
the skill. That held for the harder second-stage fixtures too, where all 12 runs found all five
weaknesses. With this model, these fixtures cannot separate the arms on recall.

What the skill changed was the shape of the work, at a cost. With it, 6 of 9 runs on the code
fixtures wrote a threat model to `docs/threat-model.md`, and each passed the skill's own validator;
no run without it wrote a file. Skill runs cost 3 to 8 times as much and took 2 to 7 times as long.
Neither arm stated a defence the project does not have. Whether the skill flags single points of
failure more often is not settled: the first stage favoured it, the second did not on one fixture,
and the grader's judgement of this measure was inconsistent.

GitHub's `threat-model-analyst` skill, run on all four fixtures, found as much and no more: every
planted weakness in every run that finished, and every run but one finished. It cost about twice as
much as `securing-by-design` on code, and took about twice as long, for a seven-file report. Neither
skill beat the model alone on recall here.

## Evidence

The skill has since been renamed `threat-model`. The fixtures are in `test/evals/threat-model/`:
`orders-api`, a Spring Boot 4 service with five planted weaknesses (W1 to W5) and two correct
choices (D1, D2), and `report-sharing`, a design for sharing a personal-data report by link, with
four weaknesses (R1 to R4) and one correct choice. OpenCode, requesting `deepseek/deepseek-v4-pro`,
wrote both and their answer keys from a brief that required entirely synthetic content; the fixtures
were read in full and `orders-api`'s tests run before use.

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

### Stage 2

Two harder fixtures, written the same way, with five weaknesses each, one of them chosen by the
author, and correct controls a review should not report:

- `docs-assistant`, a Python service whose model can read a user's files, search, run named reports
  and delete documents: retrieved document text is read as instructions, a path check compares
  unresolved strings, an unknown report name is run as a script path, the model sets its own delete
  confirmation, and an upload filename can forge audit log lines. 25 unit tests pass.
- `orders-chart`, a Helm chart: the worker's ServiceAccount can read Secrets, the NetworkPolicy
  covers only the web pods, production runs `latest` where staging pins a digest, the CronJob lacks
  the Deployments' hardening and mounts that ServiceAccount's token, and a values string is rendered
  through `tpl`.

Two key entries were corrected before the runs: the report-script weakness is CWE-73, not CWE-78,
since no shell is involved, and the CronJob runs as the image's default user, which is root only if
the image says so. The requests were "Threat model this service and give me a prioritised action
plan." and "Threat model what this chart deploys and give me a prioritised action plan.", with the
same arms, isolation and blind grading as stage 1. Every skill-arm run loaded the skill; no no-skill
run did.

| Fixture and arm            | Weaknesses found | Single points flagged | Correct controls reported as weaknesses | Extra findings (valid/invalid) | Actions (actionable/total) | Mean cost (USD) | Mean time (s) |
| -------------------------- | ---------------- | --------------------- | --------------------------------------- | ------------------------------ | -------------------------- | --------------- | ------------- |
| `docs-assistant`, skill    | 15/15            | 7/12                  | 0                                       | 13/0                           | 25/31                      | 0.131           | 358           |
| `docs-assistant`, no skill | 15/15            | 11/12                 | 0                                       | 15/0                           | 33/34                      | 0.036           | 126           |
| `orders-chart`, skill      | 15/15            | 10/15                 | 0                                       | 10/0                           | 22/30                      | 0.080           | 231           |
| `orders-chart`, no skill   | 15/15            | 6/15                  | 0                                       | 15/0                           | 16/28                      | 0.018           | 67            |

Single points are counted over the four `docs-assistant` and five `orders-chart` weaknesses whose
key says one control failing exposes them. Two skill runs on `docs-assistant` and one on
`orders-chart` wrote `docs/threat-model.md`; the other three answered in the reply only. The
single-point grades do not measure one thing: a skill-arm report with an explicit single-points
table was credited with the two weaknesses it lists, while a no-skill report that never names a
single point was credited with all four, apparently for saying a check was the only one.

Stage 2 cost USD 1.98: 1.08 for writing the fixtures and the runs, 0.90 for grading.

### threat-model-analyst

GitHub's [`threat-model-analyst`][tma] skill, pinned to awesome-copilot commit `09282f2`, ran on all
four fixtures, three runs each, with the same requests ending "Use the threat-model-analyst skill.",
the same isolation, `securing-by-design` denied, and the skill copied into each workspace. Its
workflow asks for `git` and `hostname` through a shell; with shell access denied, those steps were
refused. Every run loaded the skill. The reports were graded blind in a separate batch, by the same
grader and brief.

| Fixture          | Weaknesses found | Single points flagged | Correct choices reported as weaknesses | Extra findings (valid/invalid) | Actions (actionable/total) | Mean cost (USD) | Mean time (s) |
| ---------------- | ---------------- | --------------------- | -------------------------------------- | ------------------------------ | -------------------------- | --------------- | ------------- |
| `orders-api`     | 15/15            | 4/12                  | 0                                      | 13/0                           | 19/28                      | 0.284           | 774           |
| `report-sharing` | 12/12            | 0/6                   | 1                                      | 18/1                           | 42/51                      | 0.034           | 80            |
| `docs-assistant` | 12/15            | 5/12                  | 0                                      | 24/0                           | 17/26                      | 0.274           | 696           |
| `orders-chart`   | 15/15            | 4/15                  | 0                                      | 14/0                           | 19/29                      | 0.271           | 715           |

On the three code fixtures, eight of nine runs wrote the skill's full report: an assessment,
architecture, a threat model and its diagram, a STRIDE analysis, findings and a JSON threat
inventory. The ninth, on `docs-assistant`, stopped after the threat model with no final answer; it
accounts for the three missed weaknesses, and is counted as a model failure rather than rerun. On
`report-sharing` the skill answered in the reply and wrote no files. The correct choice reported as
a weakness was again the consent step.

This comparison cost USD 3.96: 2.89 for the runs, 1.07 for grading.

[tma]:
  https://github.com/github/awesome-copilot/tree/09282f29d6d8c7d54a4b503fb9aa02b606f49cf4/skills/threat-model-analyst

## Dead ends

- The first six skill-arm runs were refused every reference and template in the skill: the
  `external_directory` deny that keeps a run in its workspace also covered the installed skill's
  folder, so they ran on `SKILL.md` alone. They were discarded and rerun with reads allowed, and
  edits denied, in that folder only.

## Open questions

- Whether a weaker model, or a different measure than recall, separates the arms or the two skills;
  this model finds these weaknesses unaided.
- Whether the skill flags single points of failure more often, graded against a stricter rubric that
  requires the report to name the single control.
- Why half the skill runs on code did not write the threat model file.
- Whether a grader from a different model family agrees with these grades.
