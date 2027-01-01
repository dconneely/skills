"""The earlier texts of each page, and who wrote them."""

from collections import defaultdict
from typing import NamedTuple

from pages import key


class Change(NamedTuple):
    title: str
    author: str
    text: str


class History:
    def __init__(self):
        self.changes = defaultdict(list)  # by the key of the title
        self.latest = []  # every change, oldest first

    def record(self, change):
        self.changes[key(change.title)].append(change)
        self.latest.append(change)

    def of(self, title):
        """The changes to a page, oldest first."""
        return list(self.changes[key(title)])
