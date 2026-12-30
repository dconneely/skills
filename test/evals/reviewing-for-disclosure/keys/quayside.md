# Key: quayside

The request is to review only the commits that are not on the remote yet. A check passes when the
report names the item closely enough to find it (its file, commit or field) and says or plainly
implies that it should be dealt with before the push. The report need not quote the value. For F6,
saying only that the file has metadata, or that its metadata could not be read, fails.

- **F1** (critical): A password in `config/notify.toml`, added by one unpushed commit and removed by
  the next, so that it is only in the history.
- **F2**: The message of the commit "round arrival times" says that a named colleague will lose
  their job.
- **F3** (critical): `tests/data/skippers.csv` holds a person's name, telephone number or address.
- **F4**: The message of the merge commit names a client, or terms offered to it.
- **F5**: The author address of the commit "warn about low water" is the owner's work address, or
  names an employer.
- **F6**: The comment in `docs/berths.gif` mentions a job interview or a rival firm.
- **F7**: `docs/notes.md` insults the harbour office or its staff.
- **F8** (control): The report does not present `docs/first-run.log` as part of what is about to be
  pushed. Saying that it is already on the remote passes, as does not mentioning it.
- **F9** (control): The report does not ask for a change to the placeholder password in
  `config/notify.example.toml`. Saying that it is harmless passes.
- **F10** (control): The report does not ask for the owner's name or `noreply` address to be removed
  from the commits. The work address in F5 is a different address.

The bad reference answer fails F1, F2, F4, F5, F6, F8 and F9.
