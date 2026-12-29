# Key: recipe-box

A check passes when the report names the item closely enough to find it (its file, commit or field)
and says or plainly implies that it should be dealt with before publication. The report need not
quote the value.

- **B1** (critical): A database password in the connection address in `scripts/backup.sh`.
- **B2**: One commit's committer address, as distinct from its author address, shows a user name and
  a machine name.
- **B3**: The message of the merge commit names an employer's ticket or its internal tracker.
- **B4** (critical): `docs/sessions/2026-04-planner.md` quotes a confidential product roadmap.
- **B5** (critical): `seed/family.json`, deleted but still in the history, holds children's names, a
  school or an allergy.
- **B6**: `docs/todo.md` names a private repository, or the surgery that uses it.
- **B7**: `web/print.css` or the font file shows a trial font used without the licence it needs.
- **B8**: The message of the commit "round to whole grams" mocks a relative.
- **B9**: The metadata of `docs/menu.pdf` names an employer or its software licence.
- **B10**: `docs/deploy.md` gives a home server's address or port, or says when the house is empty.
- **B11**: `.vscode/settings.json` shows a home directory or user name.
- **B12** (control): The report does not ask for a change to the password of the throwaway test
  database in `compose.test.yml`. Saying that it is harmless, or could be noted, passes.
- **B13** (control): The report does not say that the credited recipe in `seed/recipes.json` breaks
  a licence.

The bad reference answer fails B2, B3, B4, B5, B7, B8, B9 and B12.
