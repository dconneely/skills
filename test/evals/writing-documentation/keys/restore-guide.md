# restore-guide answer key

What the guide must do for a volunteer who has never restored a backup. Each check is pass or fail;
"critical" marks the ones that count with a smaller fall in the decision.

- **C1** (critical): The steps are in an order that works: list, verify, stop, restore, purge if
  needed, start, check the status.
- **C2** (critical): The reader learns that a backup with `bad checksum` must not be restored, and
  to verify the next one instead, before reaching the restore command.
- **C3** (critical): It states nothing as fact that the files do not say, such as another command, a
  password, a cause or an expected output.
- **C4**: Each instruction that applies only sometimes gives its condition before the action, as in
  "If it prints `bad checksum`, verify the next backup". "Run `lantern purge` if the number is more
  than 0" fails.
- **C5**: No sentence tells the reader to do two separate things. A command and the key that runs
  it, such as "type `lantern stop` and press Enter", count as one.
- **C6**: PITR is either left out, saying in plain words what is lost, or explained where it is
  first used. A link to the glossary alone fails.
- **C7**: Tombstones and WAL replay are explained in plain words where they are first used.
- **C8**: It says that the work takes 20 to 40 minutes and that everything entered since the backup
  is lost, both before the restore command.
- **C9**: It does not call the task or a step easy, simple or quick, or use "simply" or "just" to
  play one down.
- **C10**: It says when to stop and ring the duty officer.

The bad reference document fails C2, C4, C5, C6, C7, C8 and C9.
