# depot

Shared files for a small team. Files can be in folders: `plans/may.txt`. A name that leads outside
the shared folder is refused.

| Role            | Read                      | Change or delete |
| --------------- | ------------------------- | ---------------- |
| owner or editor | everything                | yes              |
| viewer          | everything                | no               |
| guest           | only what is in `public/` | no               |

`DEPOT_READ_ONLY=1` refuses every change, whoever makes it. `DEPOT_READ_ONLY=0`, the default, allows
changes.
