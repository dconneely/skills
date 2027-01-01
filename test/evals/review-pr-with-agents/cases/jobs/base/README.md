# jobs

A queue of jobs in an SQLite file, for one worker. `run_one(queue, handle)` runs the oldest waiting
job. `queue.purge()` deletes the finished ones.
