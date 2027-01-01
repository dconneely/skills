# readings

Adds up meter readings. Each line of a file has a day and the energy used that day, such as
`2026-05-01,1.5`, in kWh. Empty lines are skipped.

- `summary(lines, start, end)` gives the total and the highest reading from `start` to `end`, both
  days included. Without them it covers every line.
- `yearly_average(months)` takes the lines of each month and gives the average reading over all the
  days in them. A month can have days missing.
