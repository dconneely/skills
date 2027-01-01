"""The database."""

import sqlite3
from typing import NamedTuple

SCHEMA = """CREATE TABLE IF NOT EXISTS events (
    parcel TEXT NOT NULL, code TEXT NOT NULL, at TEXT NOT NULL, place TEXT NOT NULL)"""


class Event(NamedTuple):
    parcel: str
    code: str
    at: str
    place: str


class Store:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute(SCHEMA)

    def add(self, events):
        """Save some events: all of them, or none if one fails."""
        with self.db:
            self.db.executemany("INSERT INTO events VALUES (?, ?, ?, ?)", events)

    def events(self, parcel):
        """What happened to a parcel, earliest first."""
        rows = self.db.execute("SELECT * FROM events WHERE parcel = ? ORDER BY at", (parcel,))
        return [Event(*row) for row in rows]

    def parcels(self):
        return [row[0] for row in self.db.execute("SELECT DISTINCT parcel FROM events ORDER BY parcel")]
