---
ownership: authored
---

# Document purposes and reader checks

Use this reference when choosing a structure or checking whether a document works for its audience.
Follow the user's requested format and repository templates first. These are original examples, not
mandatory templates.

## Choose the reader's task

[Diataxis](https://diataxis.fr/) distinguishes tutorials, how-to guides, reference and explanation.
Use those distinctions where helpful, without forcing decision records or reports into them.

| Reader's need                       | Useful form     | Include                                                                 | Avoid                                                      |
| ----------------------------------- | --------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------- |
| Learn by completing a first task    | Tutorial        | Prerequisites, a bounded path, expected results and checkpoints.        | Unnecessary branches and a complete API catalogue.         |
| Complete a known task               | How-to guide    | Starting conditions, actions, verification and relevant recovery steps. | A long conceptual introduction before the actions.         |
| Look up exact behaviour             | Reference       | Inputs, outputs, defaults, constraints, errors and version scope.       | An invented narrative that hides lookup information.       |
| Understand a mechanism or trade-off | Explanation     | Concepts, relationships, reasons, alternatives and limits.              | Presenting examples as universally required instructions.  |
| Record a design choice              | Decision record | Decision, status, context, alternatives and consequences.               | Replacing the decision with a chronology of discussions.   |
| Assess evidence or report findings  | Report          | Question, result, evidence, method, limitations and recommendations.    | Turning experimental evidence into a production guarantee. |

Keep a document mixed when the task needs that, but separate sections with different purposes. For
example, a setup guide can link to the configuration reference rather than repeat every option. Do
not add sections merely to fill out this table.

## Ask what a reader can establish

Choose questions that match the document:

- Can the intended reader identify the result or next action without the author's conversation?
- Are prerequisites and assumptions stated where they affect the task?
- Can the reader distinguish requirements, recommendations, examples and optional choices?
- Is there enough evidence to distinguish observed behaviour from inference or proposed work?
- Can the reader verify completion or recognise an error without guessing an expected result?
- Are limits, unresolved questions and incompatible versions visible?

For a decision record, ask why the chosen option fits and which consequences remain. For a report,
ask what its evidence does not establish. For a reference, try looking up a specific default or
error instead of reading it only from beginning to end.

## Use reader testing proportionately

For an important document, review it without relying on unstated conversation context. A separate
human reader or an approved fresh-context review can expose assumptions the author no longer sees.
Compare answers with the source evidence, not merely with whether the answers sound plausible.

Reader testing is optional. Do not spawn agents, share private documents with external services or
require repeated approval stages just because this reference mentions them. Fix demonstrated
ambiguity without adding background that the intended reader does not need.
