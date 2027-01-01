"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import logging
import os
import sqlite3
import sys
import tempfile

from jobqueue import Queue
from worker import run_one

logging.disable(logging.CRITICAL)


def E1():
    queue = Queue(":memory:")
    queue.put("x")
    run_one(queue, int)
    assert queue.count("failed") == 1


def E2():
    queue, kept = Queue(":memory:"), []
    for n in range(250):
        queue.put(str(n))
    while run_one(queue, str):
        pass
    queue.purge(kept.append)
    assert (len(kept), queue.count("done")) == (250, 0)


def E3():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "jobs.db")
        db = sqlite3.connect(path)
        db.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, body TEXT NOT NULL, "
                   "state TEXT NOT NULL DEFAULT 'waiting')")
        db.close()
        queue = Queue(path)
        try:
            queue.put("a")
            works = True
        except sqlite3.OperationalError:
            works = False
        queue.db.close()
    assert works

if __name__ == "__main__":
    globals()[sys.argv[1]]()
