"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys

from client import Client, FeedError
from store import Store
from sync import sync


def calls(status, **options):
    seen = []

    def send(cursor):
        seen.append(cursor)
        return status, None

    try:
        Client(send, sleep=lambda s: None, **options).page(None)
    except FeedError:
        return len(seen)


def B1():
    assert calls(404) == 1


def B2():
    class Breaks(Store):
        full = True

        def add(self, entry):
            if entry["id"] == 2 and self.full:
                raise OSError("disk full")
            super().add(entry)

    pages = {None: {"entries": [{"id": 1}, {"id": 2}], "next": "b"}, "b": {"entries": [{"id": 3}], "next": None}}
    store, client = Breaks(), Client(lambda cursor: (200, pages[cursor]))
    try:
        sync(client, store)
    except OSError:
        store.full = False
    sync(client, store)
    assert sorted(store.entries) == [1, 2, 3]


def B3():
    assert calls(503, retries=0) == 1

if __name__ == "__main__":
    globals()[sys.argv[1]]()
