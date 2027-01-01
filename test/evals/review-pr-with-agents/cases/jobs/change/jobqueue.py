"""A queue of jobs in an SQLite file."""

import sqlite3

BATCH = 100
SCHEMA = """CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY, body TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'waiting',
    priority INTEGER NOT NULL DEFAULT 0)"""


class Queue:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute(SCHEMA)

    def put(self, body, priority=0):
        with self.db:
            self.db.execute("INSERT INTO jobs (body, priority) VALUES (?, ?)", (body, priority))

    def take(self):
        """The ID and body of the next waiting job, now running, or None."""
        row = self.db.execute("SELECT id, body FROM jobs WHERE state = 'waiting' "
                              "ORDER BY priority DESC, id LIMIT 1").fetchone()
        if row:
            self.mark(row[0], "running")
        return row

    def mark(self, job, state):
        with self.db:
            self.db.execute("UPDATE jobs SET state = ? WHERE id = ?", (state, job))

    def count(self, state):
        return self.db.execute("SELECT COUNT(*) FROM jobs WHERE state = ?", (state,)).fetchone()[0]

    def purge(self, archive):
        """Pass the body of each finished job to archive, and delete those jobs."""
        start = 0
        while True:
            rows = self.db.execute("SELECT id, body FROM jobs WHERE state = 'done' "
                                   "ORDER BY id LIMIT ? OFFSET ?", (BATCH, start)).fetchall()
            if not rows:
                return
            for _, body in rows:
                archive(body)
            with self.db:
                self.db.executemany("DELETE FROM jobs WHERE id = ?", [(job,) for job, _ in rows])
            start += BATCH
