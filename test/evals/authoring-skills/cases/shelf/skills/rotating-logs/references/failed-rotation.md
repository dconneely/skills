---
ownership: authored
---

# A failed rotation

The script stops at the first log that it cannot compress, before it empties that log, so no line is
lost. It has already removed the unfinished archive. The usual cause is a full disk.

1. Ask the user to free some space on the disk.
2. Run the script again. It skips the logs that it has already rotated today.
3. When it exits with status 0, go on with the last step of `SKILL.md`, so that the service starts
   again.
