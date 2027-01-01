---
name: rotating-logs
description: >-
  Compress a service's log files and delete old archives. Use when a log folder fills the disk, or
  when asked to rotate, compress or clean up logs. Not for searching or analysing logs.
---

# Rotating Logs

Free disk space without losing a log line that is less than 30 days old.

## Steps

1. Ask the user to stop the service, because lines that it writes during the rotation are lost. Done
   when the user says that it has stopped.
2. Show the user the folder's path, its size (`du -sk DIR`) and what will be deleted
   (`find DIR -maxdepth 1 -name '*.log.*.gz' -mtime +30`). Done when the user agrees.
3. Run `sh scripts/rotate.sh DIR`. It compresses each log, tests the archive, empties the log, and
   deletes archives older than 30 days. A log that was already rotated today is left as it is. Done
   when it exits with status 0.
4. Tell the user how much smaller the folder is now, which logs were left, and that the service can
   start again.

If the script stops because an archive does not pass its test, read
[a failed rotation](references/failed-rotation.md).
