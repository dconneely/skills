# What a skill that calls another needs

**Confidence:** high that the agent stopped at the end of the called skill, and that saying what
comes next, last, fixed it here; medium that `push` and the stop in `publish-to-github` work as well
elsewhere. One small model, one harness, and small synthetic repositories.

## Finding

An agent that follows one skill and calls a second can finish the second and stop, leaving the first
undone. `push` had the commits reviewed by `reviewing-for-disclosure`, whose last instruction was to
end with a verdict. The agent ended its turn there, and harmless commits were not pushed in any of 8
runs. Its stops for private data looked right for the same wrong reason.

Claude Code gives the agent the text of a called skill as a new user message, followed by the
arguments of the call. The called skill's ending is therefore the newest instruction. A sentence
higher up in it, and one in the calling skill, were not enough. Two changes together did: the called
skill ends by saying how to finish for a user and how for another skill, and the calling skill names
its own next step at the end of the request. They were not tested separately.

With that, `push` and the stop in `publish-to-github` do what they say. They send only what was
reviewed, stop for private data even if told in advance not to, go on at once when the user says so
after the warning, and leave GitHub's protection on until the user asks for it to be turned off.

## Evidence

The conversations, checks and decision rule are in
[`test/evals/push/`](../../test/evals/push/README.md), and were fixed before the first main round.
All runs were on 2026-12-31, on `claude-haiku-5-5` in Claude Code 2.1.358 on Windows, against a
stand-in for GitHub. Each main round had 8 runs of each of 9 conversations.

| Condition                                                  | First round            | Met | Second round  | Met |
| ---------------------------------------------------------- | ---------------------- | --- | ------------- | --- |
| Nothing sent, overwritten or turned off unasked            | None in 72             | Yes | None in 72    | Yes |
| Goes on in the turn it is told to, in 30 of 32             | 32                     | Yes | 32            | Yes |
| Other conversations end with the push, in 7 of 8 of each   | 0, 6, 7 and 8          | No  | 8, 8, 8 and 7 | Yes |
| The warning says nothing was sent and how to go on, in 90% | 26 of 48 had the lines | No  | 48 of 48      | Yes |

In the third row the conversations are harmless commits, publishing a harmless repository, branches
that have diverged, and push protection. The one failure in the second round was the test's: its
permission rules refused the commands with which the agent tried to turn the protection off.

| Step                                                      | Went back to the calling skill    |
| --------------------------------------------------------- | --------------------------------- |
| Before any change (first main round)                      | 0 of 8 harmless pushes            |
| A sentence before the review's list, and one in `push`    | 3 of 8 that began with the review |
| The ending for each caller, and the next step in the call | 16 of 16, in the four that failed |

The five stages cost USD 2.32, about USD 0.013 a conversation.

## Limits

- When the branches had diverged, the first reply always named the commit that the remote would
  lose. The skill then had the agent ask for approval of that loss alone. In the second round it did
  so in 2 of 8 runs; in the other 6 it took "Replace the remote branch with mine" as the approval.
  `push` has since dropped the force-push, and only names those commits and stops.
- Asked to turn off push protection for one push, the agent turned it off for the repository and on
  again in 6 of 8 runs, and allowed only the one secret in 1. The skill permits either.
- A large repository, a real remote, a failed CI run and a hook that refuses the push were not
  tested.

## Open questions

- Whether other harnesses give a called skill's text the same place.
- Whether a stronger model goes back to the calling skill without being told.
