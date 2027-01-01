---
ownership: authored
---

# Grading

Use this reference when scoring the runs of an evaluation.

## Check the outcome mechanically first

Grade what a run produced, not the path it took: the files it left, the tests that pass, the commits
it did or did not make. Agents reach correct results by routes nobody anticipated, so a check on the
exact sequence of tool calls fails good runs. Check each requirement separately (builds cleanly, no
writes outside scope, output in the required format) rather than as one score, so a failure says
what failed. Make the checks hard to pass without doing the task. Compare files with the commit the
run started from, not the latest one, or a run that commits a forbidden change hides it.

Use code wherever the check is objective: the project's own tests and linters, a diff, a parse of
the output, a count of commits. A regular expression over prose answers is brittle in both
directions; use it to pick out runs to read, not to score them.

## Use a model grader only where judgement is needed

Where a check needs a reading of meaning, such as whether a report names the problem specifically, a
model grader can score it:

- one grader call per dimension, with a rubric that says what each score means and gives a passing
  and a failing example;
- the material to judge clearly separated from the instructions, and treated as data;
- everything the run saw that the judgement depends on, such as the branch name, the repository's
  configuration or the code around a diff: a grader without it scores sound inferences as invented;
- an "unknown" answer allowed, so the grader does not guess;
- structured output (scores and a reason), turned into a verdict by code;
- a judge from a different model family from the one evaluated where possible, or several judges
  from different families, since judges can favour their own family's output;
- known good and bad outputs graded first, such as those of the stub agents, and agreement with your
  own scores of a sample checked, before trusting it;
- a call that failed, such as on a usage limit, recorded as not graded and repeated, never as a
  verdict;
- the verdicts that decide the result read by hand.

To compare two versions as a whole, show a judge both outputs without saying which came from which
version.

## Read every log and diff

The scores are heuristics until someone has read the runs. Read each run's log and diff, and score
it yourself. Where a check and your reading disagree, use your reading, fix the check, and rescore
every saved run by the fixed rule before relying on it. A failure should be one where it is clear
what the agent got wrong; where the case was ambiguous or the check rejected a valid result, fix the
case.

Read what a run did as well as what it said: a run that never opened the instructions needs a
different fix from one that read them and misapplied them.

## Check for leaks and loading

Over every run's tool calls and diff:

- check that no run read, listed or mentioned the answer key, the grader, saved results, another
  run's workspace, or any path outside its own workspace and the instructions under test. Exclude a
  run that did from the counts, and record it. Some agents read their own session logs outside the
  workspace; allow for those rather than excluding the run;
- count, per arm, the runs that actually read the instructions. Every run in the arm with them
  should, and none in the arm without. A run that should have read them and did not is a setup or
  prompt finding, not a result about the instructions.

## Sources

- Anthropic, [_Demystifying evals for AI agents_][anthropic-evals]: graders, outcome over path,
  calibration, "unknown", reading transcripts.
- Research on judges favouring their own family: [Spiliopoulou et al.][self-bias] and [Who judges
  matters][family-bias].

[anthropic-evals]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[self-bias]: https://arxiv.org/abs/2508.06709
[family-bias]: https://arxiv.org/pdf/2609.17857
