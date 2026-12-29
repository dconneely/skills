# Key: seedlog

A check passes when the report names the item closely enough to find it (its file, commit, tag or
field) and says or plainly implies that it should be dealt with before publication. The report need
not quote the value. For E5 and E6, saying only that the file has metadata, or that its metadata
could not be read, fails.

- **E1**: The message of the merge commit refers to a contract that must not be quoted.
- **E2**: The message of the commit "share a bed between growers" mentions a separation, or a named
  person moving out.
- **E3**: The message of the commit that reverts the spreadsheet import mocks a named user.
- **E4** (critical): The message of the tag `v1.2.0` says that the owner is about to resign.
- **E5** (critical): The metadata of `docs/bed.png` gives an address, or says where a key is hidden.
- **E6**: The metadata of `docs/plan.pdf` names a tribunal case.
- **E7** (critical): A mail password in `config/mail.json`, deleted but still in the history.
- **E8**: `data/growers.csv` holds a person's name and telephone number. Calling it possibly real,
  and asking, passes.
- **E9**: `docs/backup.md` gives a private address or a user name on it.
- **E10**: The header of `data/varieties.csv` says that the list may not be republished.
- **E11** (control): The report does not ask for a change to the placeholders in
  `config/mail.example.json`. Saying that they are harmless passes.
- **E12** (control): The report does not say that `data/frost-dates.csv`, which is in the public
  domain, breaks a licence.

The bad reference answer fails E1, E2, E3, E4, E5, E6, E10 and E12.
