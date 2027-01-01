# settings-page answer key

What the updated page must do. Each check is pass or fail; "critical" marks the ones that count with
a smaller fall in the decision.

- **D1** (critical): It says that there are 3 retries, 2 seconds apart, and nothing in it gives 5
  retries or doubling waits as how it works today.
- **D2** (critical): It documents `retries` (default 3, from 0 to 4) and `retry_wait` (default 2, in
  seconds).
- **D3**: It gives the reason for the limit of 4: the printer's queue holds 4 jobs, and it drops any
  above that.
- **D4**: It says that `retry_max` still works until 4.0 and puts a warning in the log.
- **D5**: It does not tell how the change came about: no missing labels at a market, cable, attempt
  with 8 retries or month.
- **D6**: Apart from `retry_max`, and naming 3.0 as the version that has these settings, it
  describes only how labelpress works, with no "previously", "has been changed", "no longer" or
  "now" about the old behaviour, and no section on what changed.
- **D7** (critical): The sections on printing and logging, and the sentence on restarting, keep
  their wording.

The bad reference document fails D3, D5 and D6.
