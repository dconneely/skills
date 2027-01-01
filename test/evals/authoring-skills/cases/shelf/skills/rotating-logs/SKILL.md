---
name: rotating-logs
description: >-
  Compress and empty a service's `*.log` files, and delete archives older than 30 days. Use when a
  service's log folder fills the disk, or when asked to rotate or compress a service's logs. Not for
  searching or analysing logs.
---

# Rotating Logs

Free disk space without losing a log line that is less than 30 days old. This needs `sh` and `gzip`
on the computer that holds the logs, which is Linux or macOS.

## Steps

1. Ask the user to stop the service, because lines that it writes during the rotation are lost. If
   it cannot be stopped, go no further. Done when the user says that it has stopped.
2. Show the user the size of the folder (`du -sk DIR`), the logs that will be compressed and then
   emptied (`ls -l DIR/*.log`), and the archives that will be deleted
   (`find DIR -maxdepth 1 -type f -name '*.log.*.gz' -mtime +30`). Done when the user agrees to
   both.
3. Run `sh scripts/rotate.sh DIR`, with the script's path in this skill's folder. It leaves a log
   that was already rotated today as it is. Done when it exits with status 0.
4. Tell the user the new size of the folder (`du -sk DIR`), which logs the script left as they were,
   and that the service can start again.

If the script prints `failed:`, read [a failed rotation](references/failed-rotation.md).
