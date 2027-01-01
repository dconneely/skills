# Restoring, for the handbook

- All of it is done in the Terminal on the office computer. Takes 20 to 40 minutes.
- `lantern backups` lists the backups, newest first. Use the newest.
- `lantern verify ID` before anything else. Don't restore a backup if that prints `bad checksum`,
  take the next one down and verify that instead.
- Service has to be off: `lantern stop`. Skip it if `lantern status` already says `stopped`.
- `lantern restore ID`. No PITR, so anything entered since the backup is gone.
- It says at the end how many tombstones it brought back. Run `lantern purge` if it's more than 0,
  otherwise deleted members are back on the mailing list.
- `lantern start`, then `lantern status`. Should be `ready`. `WAL replay` just means wait, can be 10
  minutes.
- If it isn't `ready` after that, stop and ring the duty officer. Number's on the office wall.
