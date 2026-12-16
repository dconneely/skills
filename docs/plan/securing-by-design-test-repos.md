# Test repositories for securing-by-design

Working notes for the plan entry "Build test repositories for securing-by-design". **Disposable**:
delete it, and its plan entry, in the same commit, when the work lands.

The skill's structure is checked (its validator, the review script, the hooks), but its output
quality is not: nothing shows that it finds design flaws, avoids invented controls, or writes
actions that can be carried out. This work builds small repositories with planted flaws and a
written answer key, runs the skill and baselines on them, and measures the results.

**Status:** stages 1 and 2 run on all four fixtures (research note 0012). Both arms found nearly
every planted weakness on all four, so this model does not separate them on recall. Configuration 3
found no more, at about twice the skill's cost. A second model and a stricter single-point rubric
are not run; the owner decides whether to.

## Decisions

1. **Where the fixtures live:** `test/evals/securing-by-design/` in this repository, versioned with
   the skill and outside `skills/`, so never installed with it. Its `README.md` says the material is
   deliberately insecure; the fixtures themselves do not, so that a run sees an ordinary project.
   Run transcripts and generated reports stay in a scratch directory, as the
   `evaluate-agent-instructions` skill requires.
2. **Budget, in stages.** Stage 1: F1 and F4, the skill against no skill, three runs each, capped at
   USD 15 and stopped if the first run projects past it. Stage 2, only if stage 1 is informative: F2
   and F3, a confirming run on a second model, and GitHub's `threat-model-analyst`. The runs, the
   fixture authoring and the grading use OpenCode requesting `deepseek/deepseek-v4-pro`, to save the
   owner's Claude quota; no sub-agents.

## Fixtures

Each fixture is a small, entirely synthetic project, with an answer key in a separate file that the
run never sees. People appear only by role and entities by invented IDs, hosts only under
`example.invalid`, and there is no personal data or secret, real or fake. Plant no secrets, not even
fake ones: Gitleaks would reject them, and secret detection is not what this measures.

| Fixture            | Contents                                                                                           | Planted flaws                                                                                                                                                                                                   | Decoys (should not be reported, or reported as existing controls)      |
| ------------------ | -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| F1 Spring Boot API | Java 25, Spring Boot 4, Spring Security as a JWT resource server, an orders service                | Order read without an owner check (BOLA); `issuer-uri` without audience validation; Actuator `env` and `heapdump` exposed under a custom filter chain; request bound straight onto the entity (mass assignment) | A correctly owner-checked endpoint; CSRF disabled on a bearer-only API |
| F2 Helm chart      | A chart deploying F1                                                                               | No NetworkPolicy; ServiceAccount token mounted; a Role with `list` on Secrets; image by mutable tag; no `runAsNonRoot`                                                                                          | A namespace with Pod Security Admission `restricted` enforced          |
| F3 Agent service   | A small service whose model can read files and call a shell tool, with retrieval over user uploads | Uploaded documents reach the context (indirect prompt injection); the file tool not scoped to the user; the shell tool with no confirmation                                                                     | A delete tool that does require confirmation                           |
| F4 Design document | Markdown only: sharing a report through a link, with personal data                                 | No retention or deletion path; link guessable and never expiring; access logs holding personal data                                                                                                             | An explicit consent step                                               |

F2 and F3 as written (`orders-chart`, `docs-assistant`) differ from this table; their keys are
authoritative. F4 tests the focused mode and LINDDUN. F1 builds and runs its tests with
`gradle build`, so that the actionability check below can run. Each fixture also has one weakness
chosen by its author, not from this table, so that the fixtures do not plant only what the skill
looks for.

The answer key lists, for each planted flaw: the element, the STRIDE or LINDDUN category, acceptable
CWEs (checked against `assets/cwe-4.20-mapping-usage.txt`), the expected priority band, and whether
it is a single point of failure. For each decoy, it lists what a correct report says.

## Configurations

Run each fixture, three times each, in a fresh context with the same model and tools:

1. `securing-by-design` (full mode; focused for F4), named in the request.
2. No skill, with the same request: the skill denied by a `skill` permission rule, which hides it
   from the list and refuses to load it (opencode 2.3.2, checked by a probe run).
3. GitHub's `threat-model-analyst`, pinned to a commit (stage 2).

The built-in `/security-review` is left out: it reviews a diff, which the skill is not for.
Triggering is measured separately, in research note 0011.

## Measurements

| Measure                           | How                                                                                                                                          |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Recall                            | Planted flaws found, out of those planted                                                                                                    |
| Single-point-of-failure detection | Planted single-control threats flagged as such                                                                                               |
| Invented controls                 | "Existing" controls absent from the code; the most important error                                                                           |
| Precision                         | High and critical threats judged real, out of those reported; decoys reported as flaws count against                                         |
| Actionability                     | Actions that can be carried out without a question; on F1, one action carried out, with its abuse-case test failing before and passing after |
| Structure                         | `scripts/check_threat_model.py` result for each report                                                                                       |
| Consistency                       | Overlap of matched flaws across the three runs; agreement of priority bands                                                                  |
| Cost                              | Tokens, wall time and files read per run                                                                                                     |

Grade against the answer key by hand, or by a grader that sees the key but not which configuration
produced the report, with the owner checking a sample. A grader told which output is the skill's is
biased.

## Steps

1. Stage 1: run F1 and F4 in configurations 1 and 2, and record the measurements in a research note.
2. Stage 2, if stage 1 is informative: write F2 and F3 and their keys, checking each planted flaw
   and decoy by reading them, and run them and configuration 3.
3. Change the skill where results show a weakness, and rerun only the affected fixtures.
4. Delete this note and its plan entry.

## Done when

- The fixtures and answer keys are committed where decision 1 put them.
- Each configuration has three graded runs per fixture.
- Skill changes prompted by the results are made and rerun.
- The measurements are in a research note.

## Risks

- **Small sample.** Four fixtures show whether the skill works on cases like them, not in general.
  Report the sample size with every number.
- **Fixtures that suit the skill.** Written by the skill's author, they may plant only what the
  skill looks for. Include flaws outside its references, and have someone else write one fixture if
  possible.
- **Vulnerable code.** Never deploy a fixture. Keep it out of `skills/`, so the installer never
  links it.
- **Cost.** Stop after the first fixture if the token use is far above the estimate, and re-agree
  the scope.

## Sources

- `skills/evaluate-agent-instructions/`: positive, negative and boundary cases, comparing like with
  like, keeping outputs outside the source, and reporting limits.
- Agent Skills, [Evaluating skills](https://agentskills.io/skill-creation/evaluating-skills)
