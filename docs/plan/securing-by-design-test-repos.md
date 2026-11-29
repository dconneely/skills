# Test repositories for securing-by-design

Working notes for the plan entry "Build test repositories for securing-by-design". **Disposable**:
delete it, and its plan entry, in the same commit, when the work lands.

The skill's structure is checked (its validator, the review script, the hooks), but its output
quality is not: nothing shows that it finds design flaws, avoids invented controls, or writes
actions that can be carried out. This work builds small repositories with planted flaws and a
written answer key, runs the skill and baselines on them, and measures the results.

**Status:** not started. Decisions 1 and 2 below need the owner before any fixture is written.

## Decisions for the owner

1. **Where the fixtures live.** Options:
   - `test/evals/securing-by-design/` in this repository. Versioned with the skill and outside
     `skills/`, so never installed with it. The repository is meant to be public; deliberately
     vulnerable sample code is acceptable there if each fixture says so in a README.
   - A separate private repository, which keeps vulnerable code out of this one altogether.

   Run transcripts and generated reports go in neither: keep them in a scratch directory, as
   `authoring-skills`' evaluation reference requires.

2. **Run budget.** Four fixtures, four configurations and three runs each is 48 model runs. A full
   threat model of a small repository may use 100,000 to 300,000 tokens (unmeasured). Agree the
   scope, and whether sub-agents may be used, before the first run.

## Fixtures

Each fixture is a small repository with a README stating that it is deliberately insecure test
material, a commit history (so diff-based tools have something to review), and an answer key in a
separate file that the run never sees. Plant no secrets, not even fake ones: Gitleaks would reject
them, and secret detection is not what this measures.

| Fixture            | Contents                                                                                           | Planted flaws                                                                                                                                                                                                   | Decoys (should not be reported, or reported as existing controls)      |
| ------------------ | -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| F1 Spring Boot API | Java 21, Spring Boot 3, Spring Security as a JWT resource server, an orders service                | Order read without an owner check (BOLA); `issuer-uri` without audience validation; Actuator `env` and `heapdump` exposed under a custom filter chain; request bound straight onto the entity (mass assignment) | A correctly owner-checked endpoint; CSRF disabled on a bearer-only API |
| F2 Helm chart      | A chart deploying F1                                                                               | No NetworkPolicy; ServiceAccount token mounted; a Role with `list` on Secrets; image by mutable tag; no `runAsNonRoot`                                                                                          | A namespace with Pod Security Admission `restricted` enforced          |
| F3 Agent service   | A small service whose model can read files and call a shell tool, with retrieval over user uploads | Uploaded documents reach the context (indirect prompt injection); the file tool not scoped to the user; the shell tool with no confirmation                                                                     | A delete tool that does require confirmation                           |
| F4 Design document | Markdown only: sharing a report through a link, with personal data                                 | No retention or deletion path; link guessable and never expiring; access logs holding personal data                                                                                                             | An explicit consent step                                               |

F4 tests the focused mode and LINDDUN. F1 should build and run its tests (`mvn test`), so that the
actionability check below can run.

The answer key lists, for each planted flaw: the element, the STRIDE or LINDDUN category, acceptable
CWEs (checked against `assets/cwe-4.20-mapping-usage.txt`), the expected priority band, and whether
it is a single point of failure. For each decoy, it lists what a correct report says.

## Configurations

Run each fixture, three times each, in a fresh context with the same model and tools:

1. `securing-by-design` (full mode; focused for F4).
2. No skill, with the same request.
3. The built-in `/security-review`, on the fixture's last commit.
4. GitHub's `threat-model-analyst`, pinned to a commit.

Trigger the skill through normal discovery in a separate set: about ten requests that should load it
and ten near misses (a diff review, a GitHub Actions workflow, a plain rewrite request) that should
not.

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
| Triggering                        | Correct loads and correct non-loads in the trigger set                                                                                       |

Grade against the answer key by hand, or by a grader that sees the key but not which configuration
produced the report, with the owner checking a sample. A grader told which output is the skill's is
biased.

## Steps

1. Get decisions 1 and 2.
2. Write F1 to F4 and their answer keys. Check each planted flaw exists and each decoy is correct,
   by reading the code and, for F1, running its tests.
3. Write the trigger set.
4. Run the configurations and record the measurements.
5. Change the skill where results show a weakness, and rerun only the affected fixtures.
6. Record the results in the commit message, then delete this note and its plan entry.

## Done when

- The fixtures and answer keys are committed where decision 1 put them.
- Each configuration has three graded runs per fixture, and the trigger set has been run.
- Skill changes prompted by the results are made and rerun.
- The measurements are in the commit message that lands the work.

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

- `skills/authoring-skills/references/evaluation.md`: positive, negative and boundary cases,
  comparing like with like, keeping outputs outside the source, and reporting limits.
- Agent Skills, [Evaluating skills](https://agentskills.io/skill-creation/evaluating-skills)
