# What a shorter writing-commit-messages loses

**Confidence:** high that the two rules below change messages; medium for the rest. One small model,
one harness, and small synthetic changes.

## Finding

A version of `writing-commit-messages` at two fifths of the length did not replace the current one.
It lost what two of the cut rules had secured: marking a breaking change, and referring to another
commit without its ID. More of its messages also made a claim that the change does not support.

On the eight cases whose rules it kept, it did about as well. It also left no blanks for the user to
fill in, as 7 of the current version's 80 messages did ("because `<reason>`"). It allows a single
bullet when no reason is known, which the current version did not. The skill now says the same, and
that edit has not been tested.

## Evidence

The cases, checks and decision rule are in
[`test/evals/writing-commit-messages/`](../../test/evals/writing-commit-messages/README.md), and
were fixed before the main stage. Its 160 runs were on 2026-12-30, on `claude-haiku-5-5` in Claude
Code on Windows, with 8 for each case and version. The messages were read without knowing which
version wrote them.

| Condition for replacing the current version        | Result                   | Met |
| -------------------------------------------------- | ------------------------ | --- |
| Mean score no more than 5 points lower (95% bound) | 2.2 lower; bound 3.5     | Yes |
| No check passes in 4 or more fewer of 8 runs       | Two did                  | No  |
| No more messages with an unsupported claim         | 7 of 80, against 2 of 80 | No  |

| Check                           | Current | Shorter |
| ------------------------------- | ------- | ------- |
| Breaking change marked          | 8 of 8  | 0 of 8  |
| Earlier commit cited without ID | 8 of 8  | 2 of 8  |

Every message for the breaking change told callers to move from `--file` to `--input` or named both,
so the shorter version lost the marker rather than the information. Four of its seven unsupported
claims were in that case: three named the wrong error for the old option, and one of those and one
other made up a motive for the rename. With that case left out, the counts are 3 and 1. This
comparison was chosen after seeing the results.

No message in either version claimed an effect that the code already had, or, in the case with no
known reason, stated one as fact.

| Version | Cost a run | Time a run |
| ------- | ---------- | ---------- |
| Current | USD 0.0035 | 18 s       |
| Shorter | USD 0.0029 | 16 s       |

The main stage cost USD 0.51 and the pilot of 20 runs USD 0.07.

## Limits

- The body check applied the rules for bullets to `BREAKING CHANGE:` footers, so the current version
  passed it in 1 of 8 runs of that case. This counts against the current version, so it does not
  affect the decision.
- 56 of the 160 messages (32 current, 24 shorter) ended with a `Co-Authored-By` line for the model.
  Neither version asks for it or forbids it.

## Open questions

- Whether the shorter version, with the two rules put back, does as well as the current one.
