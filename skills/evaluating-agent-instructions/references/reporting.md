---
ownership: authored
---

# Reporting

Use this reference when writing up the results of an evaluation.

## What to record

Record enough for the run to be repeated and compared: the date; the instructions' revision, with a
label such as v1 or v2 where several were evaluated and what distinguishes them; each CLI and its
version; each model identifier; the exact command and time limit; what user-level configuration
loaded; the probe result; per-arm counts of runs that read the instructions; the source of each
fixture; and the per-case results for both arms. Keep logs, timings and outputs outside the
instructions' directory and outside anything that is published or installed.

## Distinguish findings from preferences

These are original synthetic examples, not findings about particular instructions.

| Observation                                                                   | Interpretation                                                                          |
| ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| A staged-only message includes an unrelated unstaged change.                  | Behavioural defect: the promised scope was violated.                                    |
| A document rewrite replaces "should" with "must" without authority.           | Fidelity defect even if readability improves.                                           |
| A host never discovers a suitable skill in several controlled positive cases. | Evidence of a discovery or description problem; investigate before assigning the cause. |
| A skill's name is not in gerund form.                                         | A local collection-policy failure, not a universal Agent Skills format violation.       |
| One output is shorter than the baseline.                                      | Not evidence of improvement unless the required meaning and usefulness are preserved.   |
| An arm passes 9 of 15 runs and the other 6 of 15.                             | No measured difference: the gap is too small to tell from chance at this sample size.   |

## State the limits

For each finding, give the case, the expected and observed behaviour, the evidence, the impact and
the uncertainty. Separate measured failures from risks inferred by reading the instructions. State
the sample size, the test and its result, and what was not exercised: models, harnesses, triggering
if only explicit loading was tested, and user-level configuration that could not be left out. Put a
result that misled, and runs excluded for leaks or setup faults, where the next reader will find
them.

Recommend the smallest change the evidence justifies. A few successful runs do not show reliability
or safety, and a pass rate is not certification.
