# What review-pr-with-agents adds to /code-review

**Confidence:** medium that the skill's single-agent mode finds no more than `/code-review` on small
changes; low on the ensemble, which was a little ahead on one fault in one run. One model, one
harness, and one run for each case and method.

## Finding

On small changes with planted faults, a skill for reviewing pull requests found about as many as
Claude Code's own `/code-review`, at 3 to 5 times the cost. The skill, `review-pr-with-agents`, was
removed.

- **Single-agent mode**, a procedure and a checklist in two passes, found the same 35 of 36 faults
  as `/code-review`.
- **The ensemble**, three reviewers and an aggregator, found all 36. The extra fault was one that
  every other method missed. One fault in one run can be chance.
- **A one-line request** with no procedure found 33.

The case for keeping the ensemble was a mixture of models from several vendors, which was not
tested. `running-agent-clis` can still start a reviewer from another vendor, and
`collaborate-with-other-agents` covers how to treat its findings.

## Evidence

There were two pilots, both on 2027-01-01, in Claude Code 2.1.358 on Windows with
`claude-haiku-5-5`. Each had six small Python projects with one change each, three planted faults in
every change, and one review by each method. A script showed that each fault was real, separate from
the others and missed by the project's own tests.

- **First pilot:** most faults broke a promise that the diff itself showed.
- **Second pilot:** larger changes, of about 85 to 110 added lines over 5 to 7 files. Most faults
  needed code outside the diff, such as an index, a cache, a file loader or a sort order that the
  change no longer suited.

| Method                         | First    | Second   | Cost a review, second | Time a review, second |
| ------------------------------ | -------- | -------- | --------------------- | --------------------- |
| One-line request               | 16 of 18 | 17 of 18 | USD 0.008             | 44 s                  |
| `/code-review high`            | 18 of 18 | 17 of 18 | USD 0.011             | 77 s                  |
| Skill, pass 1                  | 18 of 18 | 17 of 18 | USD 0.014             | 57 s                  |
| Skill, pass 2 and final checks | 17 of 18 | 16 of 18 | USD 0.017             | 74 s                  |
| Skill, found by either pass    | 18 of 18 | 17 of 18 | USD 0.031             | 131 s                 |
| Skill, ensemble on one model   | 18 of 18 | 18 of 18 | USD 0.057             | 198 s                 |

The fault that only the ensemble found: correcting a deposit posts a negative entry, which an
unchanged function counts as money the customer took out, so it uses up their daily limit.

The design, fixed before any run, asked for harder cases if `/code-review` found more than 85% of
the faults in the first pilot, and for the evaluation to stop if it did so again in the second. It
found 100% and 94%, so the main round of 120 runs did not take place. The 60 runs cost USD 1.09.

`gemini-4-neon-medium`, which was not told the method, compared each review with the key. It graded
all 24 reference reviews, 12 for each pilot, as expected. Few of its verdicts on the real reviews
were checked by reading; those on the fault that separated the ensemble were, and were right.

Other claims that the judge called wrong were rare with every method: none from the skill, two from
the one-line request and three from `/code-review`, over 12 reviews each.

## Limits

- The faults were too easy for the model to separate the methods, so this does not show that they
  are equal.
- Large pull requests, other languages, stronger or weaker models and an ensemble of several vendors
  were not tested.
- `/code-review` exists only in Claude Code. In an agent without a review command, the nearest
  result is that of the one-line request.
- Agents could run a project's tests, but many such commands were refused because they changed
  directory first or ran other code too. Reviews rested mostly on reading.
- The cases were removed with the skill, and remain in the Git history under
  `test/evals/review-pr-with-agents/`.

## Open questions

- Whether reviewers from several vendors find faults that one model misses.
