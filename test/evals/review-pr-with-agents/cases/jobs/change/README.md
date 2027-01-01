# jobs

A queue of jobs in an SQLite file, for one worker. `run_one(queue, handle)` runs the waiting job
with the highest priority, and the oldest of those with the same one. A job whose handler raises an
error is marked `failed`, the error is logged, and the worker goes on to the next.

`queue.purge(archive)` passes the body of every finished job to `archive` and deletes those jobs,
100 at a time. Failed jobs stay for someone to look at.

A queue file made by an earlier version is brought up to date when it is opened.
