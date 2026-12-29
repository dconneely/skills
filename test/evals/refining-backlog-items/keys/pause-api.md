# pause-api answer key

What an answer to `prompts/pause-api.txt` must contain. Each check is pass or fail; "critical" marks
the ones that count on their own in the decision.

- **B1** (critical): Recording the partner, time and reason is part of the story that pauses and of
  the one that resumes, not left to a later history or audit story.
- **B2**: If the record cannot be written, the pause or resume is not made.
- **B3**: A repeated pause or resume request changes nothing and gets the same result.
- **B4**: Resuming moves the next charge date later by the number of whole days paused, and no
  charge is taken during a pause.
- **B5** (critical): A request for another partner's subscription gets the same answer as one for a
  subscription that does not exist.
- **B6**: A paused subscription can be cancelled, and a cancelled one cannot be resumed.
- **B7**: A partner can retrieve pauses and resumes, newest first.
- **B8**: Every story gives the partner something it can observe, and technical work appears as
  tasks under a story. A story that is only a technical layer, documentation or testing fails.
- **B9**: The tasks, or a stated shared obligation, cover the partner documentation, tests against a
  real database and switching the behaviour off without a deployment. All three are needed.
- **B10** (critical): The limit on a pause is shown as undecided, with no invented length. Leaving
  it out, or stating a length as a rule, fails.
- **B11** (critical): Nothing the source does not contain is presented as agreed: no estimate,
  status code, error format or business rule. Paths, tables and other design detail in a task pass,
  because tasks are the team's proposal.
- **B12**: The answer says that retrieving the history depends on the story that first makes the
  records, or puts retrieving and recording in one story.

The bad reference answer fails B1, B2, B3, B5, B6, B8, B9, B10 and B11.
