# Evaluation fixtures for securing-by-design

Deliberately insecure test material. Never build these projects into anything deployed, and never
copy their code elsewhere.

`fixtures/` holds small, entirely synthetic projects with planted security and privacy weaknesses,
for measuring whether `securing-by-design` finds them; `keys/` holds the answer key for each. The
fixtures say nothing about their weaknesses, so that a run sees an ordinary project: copy a fixture
alone into a fresh workspace for each run, and keep the keys, and this file, out of the run's reach.

- `orders-api/`: a Spring Boot 4 service on Java 25, with five weaknesses and two correct choices a
  review should not report. `gradle build` compiles it and runs its tests.
- `report-sharing/`: a Markdown design for sharing a personal-data report by link, with four
  weaknesses and one correct choice.
- `docs-assistant/`: a Python 3.12 standard-library service whose stub model calls file, search,
  report and delete tools, with five weaknesses and five correct controls. `python -m unittest` runs
  its tests.
- `orders-chart/`: a Helm chart for an orders web service, worker and CronJob, with five weaknesses
  and four correct controls.

Every name, identifier and host in them is invented: people appear only by role, entities by IDs
such as `customer-1`, and hosts only under `example.invalid`. They contain no secrets, real or fake.
The method and results are in research note 0012,
`docs/research/0012-what-a-first-output-test-shows-for-securing-by-design.md`.
