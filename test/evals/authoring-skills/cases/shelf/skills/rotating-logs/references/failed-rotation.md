---
ownership: authored
---

# A failed rotation

The script stops at the first archive that it cannot write or that fails its test, before it empties
that log, so no line is lost. The usual cause is a full disk.

1. Delete the archive that the script names after `failed:`.
2. Ask the user to free some space on the disk.
3. Run the script again. It skips the logs that it has already rotated today.
4. When it exits with status 0, go on with step 4 of `SKILL.md`, so that the service starts again.
