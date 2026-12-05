---
ownership: authored
---

# Statistics

Use this reference when fixing the number of runs before an evaluation, and when deciding what its
results show. Fix both before running: adding runs until a difference appears finds differences that
are not there.

## How many runs

Match the runs to the claim:

| Claim                                             | Runs per case and arm                                 |
| ------------------------------------------------- | ----------------------------------------------------- |
| The setup works and the checks run (a smoke test) | 1                                                     |
| A change flips what most runs do                  | 3                                                     |
| One arm passes more often than the other          | 15, compared with Fisher's exact test                 |
| Instructions help across many different tasks     | 1 to 3 on each of 20 or more cases, compared per case |

At 15 runs per case and arm, a two-sided Fisher's exact test at p < 0.05 needs a gap of 5 runs when
one arm is at 0 or 15 passes, and up to 7 in the middle; no gap of 4 or fewer is significant at any
rate (verified by exact calculation). Fewer runs mislead: 6 to 8 per arm once suggested an effect
that 15 showed was not there.

Run the arms interleaved and on the same day, so both meet the same provider load and model version.
Run a small number of shell-heavy sessions at once; overloaded sessions time out and fail for
reasons that are not the instructions'.

## Which test

- **One case, two arms, pass or fail:** Fisher's exact test on the two pass counts.
- **Several cases:** test each case on its own. Cases differ in difficulty, and pooling them can
  show a difference no case has, or hide one that every case has. To combine them, use a test
  stratified by case, such as Cochran-Mantel-Haenszel.
- **Many distinct cases with one or a few runs each:** compare the arms by the per-case difference
  in score, and report the mean difference with its standard error. Pairing by case removes the
  variation in difficulty between cases. Where cases share a source, such as several questions about
  one file, cluster the standard errors by that source; clustered errors on published evaluations
  were over three times the naive ones.

Compute the test with a library, such as `scipy.stats.fisher_exact`, or `StratifiedTable` in
`statsmodels` for Cochran-Mantel-Haenszel, not by hand or from memory.

## What to measure

- **pass@k or pass^k:** pass@k is the chance that at least one of k runs succeeds, and suits work
  where one good result is enough. pass^k is the chance that all k succeed, and suits instructions
  that must work every time. At a 75% pass rate per run, pass^3 is about 42%.
- **Completion:** report how many runs finished beside the pass rate of those that did. A model that
  hangs or runs out of time has failed; leaving those runs out flatters the arm. A provider failure
  (no capacity, a usage limit, a server error) is not the model's: rerun it and do not count it.
- **Cost:** time and tokens, measured on passing runs only, since failed runs often look cheap.
  Weigh a gain in pass rate against its cost: a large gain for a few seconds is worth it, a small
  gain for double the tokens may not be.
- **Spread:** a standard deviation means something only with several runs per case.

## Sources

- Evan Miller, [_Adding error bars to evals_][miller], arXiv:2411.00640: standard errors, clustered
  errors and paired differences.
- Anthropic, [_Demystifying evals for AI agents_][anthropic-evals]: pass@k and pass^k, and isolated
  trials.
- The Agent Skills guide to [evaluating skills][agentskills-evals]: weighing pass rate against time
  and tokens.

[miller]: https://arxiv.org/abs/2411.00640
[anthropic-evals]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[agentskills-evals]: https://agentskills.io/skill-creation/evaluating-skills
