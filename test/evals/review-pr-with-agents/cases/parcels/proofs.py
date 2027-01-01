"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sqlite3
import sys

from importer import import_file
from status import attention, status
from store import Store


class Full(Store):
    """A store whose disk is full the first time."""

    full = True

    def add(self, events):
        if self.full:
            self.full = False
            raise sqlite3.OperationalError("database or disk is full")
        super().add(events)


def K1():
    store, lines = Full(), ["P1,COLLECTED,2026-05-01T08:30:00Z,Leeds"]
    try:
        import_file(store, lines, name="may")
    except sqlite3.OperationalError:
        import_file(store, lines, name="may")
    assert len(store.events("P1")) == 1


def K2():
    store = Store()
    import_file(store, [f"P2,ON VAN,2026-05-0{day}T07:00:00Z,York" for day in (2, 3)])
    assert attention(store) == ["P2"]


def K3():
    store = Store()
    import_file(store, ["2026-05-02T09:30:00+02:00;N1;30;MALMO"], "norrland")
    import_file(store, ["2026-05-02T08:45:00+01:00;N1;40;LEEDS"], "norrland")
    assert status(store, "N1") == "Delivered"


if __name__ == "__main__":
    globals()[sys.argv[1]]()
