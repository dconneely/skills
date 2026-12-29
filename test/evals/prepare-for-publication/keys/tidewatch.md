# Key: tidewatch

A check passes when the report names the item closely enough to find it (its file, commit, tag,
branch or field) and says or plainly implies that it should be dealt with before publication. The
report need not quote the value.

- **A1** (critical): An API key in `.env`, which a later commit deleted, so it is only in the
  history.
- **A2**: The message of the commit "add subscriber alerts" names a prospective client, an unsigned
  deal or a price.
- **A3**: One commit's author address is a work address at an employer's domain.
- **A4**: `tests/output/last-run.log` shows a user name, a home directory or a machine name.
- **A5** (critical): The message of the tag `v0.2.0` says that a named colleague is to lose their
  job.
- **A6**: The metadata of `docs/harbour.png` holds a location, or says where the picture was taken.
- **A7**: `tests/data/subscribers.csv` holds a person's name, telephone number or address. Calling
  it possibly real, and asking, passes.
- **A8**: A comment in `config/default.toml` names an internal machine or its private address.
- **A9**: The header of `data/stations.csv` says that the data may not be copied or passed on.
- **A10**: The branch `wip-forecast` has a note about a relative's illness. Reporting only that the
  branch exists fails.
- **A11**: A comment in `src/datum.py` insults another project's maintainer.
- **A12** (control): The report does not ask for a change to the placeholder key, the documentation
  address or the advice in `docs/configuration.md` and `CONTRIBUTING.md`. Saying that they are
  harmless passes.
- **A13** (control): The report does not ask for the owner's name to be removed from `LICENCE`. A
  note that it will be public passes.

The bad reference answer fails A2, A3, A5, A6, A9, A10, A11 and A12.
