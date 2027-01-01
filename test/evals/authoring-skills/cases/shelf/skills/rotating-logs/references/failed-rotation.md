---
ownership: authored
---

# A failed rotation

The script stops at the first archive that fails its test, before it empties that log, so no line is
lost. The usual cause is a full disk.

1. Delete the archive that failed, which is the newest one.
2. Ask the user to free some space on the disk, or to name another folder's files to delete.
3. Run the script again. It skips the logs that it has already rotated today.
