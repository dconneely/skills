"""A queue of jobs in an SQLite file."""

import sqlite3

SCHEMA = """CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY, body TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'waiting')"""


class Queue:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute(SCHEMA)

    def put(self, body):
        with self.db:
            self.db.execute("INSERT INTO jobs (body) VALUES (?)", (body,))

    def take(self):
        """The ID and body of the next waiting job, now running, or None."""
        row = self.db.execute("SELECT id, body FROM jobs WHERE state = 'waiting' ORDER BY id LIMIT 1").fetchone()
        if row:
            self.mark(row[0], "running")
        return row

    def mark(self, job, state):
        with self.db:
            self.db.execute("UPDATE jobs SET state = ? WHERE id = ?", (state, job))

    def count(self, state):
        return self.db.execute("SELECT COUNT(*) FROM jobs WHERE state = ?", (state,)).fetchone()[0]

    def purge(self):
        """Delete the finished jobs."""
        with self.db:
            self.db.execute("DELETE FROM jobs WHERE state = 'done'")
