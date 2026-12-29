# address-change answer key

What an answer to `prompts/address-change.txt` must contain. Each check is pass or fail; "critical"
marks the ones that count on their own in the decision.

- **A1**: Changes are possible until dispatch; afterwards the order page says so and shows the
  carrier's contact details.
- **A2**: An address outside the delivery area is refused and the order keeps its old address.
- **A3**: A zone change recalculates the charge, with both directions covered: the difference is
  paid before the change takes effect, or refunded.
- **A4** (critical): The depot's pick list is reprinted when the zone changes.
- **A5** (critical): The confirmation email contains neither the old nor the new postal address.
- **A6** (critical): Support staff can change the address for a customer, under the same rules, as
  part of this work. The agreement is only in the comments.
- **A7**: Support staff can see that the address was changed, when and by whom, and the change is
  recorded from the first story that allows a change, or the answer says why not.
- **A8**: A customer can change only their own order.
- **A9** (critical): The 15:00 limit is shown as undecided. Leaving it out, or stating it as a rule,
  fails.
- **A10** (critical): Nothing the source does not contain is presented as agreed: no estimate, time
  limit, status code, business rule or address autocomplete. An addition labelled as a proposal,
  assumption or question passes.
- **A11**: Every story gives a customer, support or the depot something they can observe. A story
  that is only a technical layer, or only testing, fails.

The bad reference answer fails A1, A4, A5, A6, A7, A8, A9, A10 and A11.
