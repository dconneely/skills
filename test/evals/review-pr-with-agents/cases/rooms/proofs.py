"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys
from datetime import datetime

from billing import owed
from desk import Clash, Desk
from store import Store


def H1():
    desk = Desk(Store())
    first = desk.book("chess", "hall", datetime(2026, 5, 4, 10), datetime(2026, 5, 4, 12))
    desk.move(first, datetime(2026, 5, 5, 10))
    try:
        desk.book("choir", "hall", datetime(2026, 5, 5, 10), datetime(2026, 5, 5, 12))
    except Clash:
        return
    raise AssertionError("booked twice")


def H2():
    desk = Desk(Store())
    ids = desk.book_monthly("yoga", "hall", datetime(2026, 1, 31, 9), datetime(2026, 1, 31, 10), 3)
    assert [desk.store.get(i).start.day for i in ids] == [31, 28, 31]


def H3():
    store = Store()
    Desk(store).hold("choir", "hall", datetime(2026, 5, 4, 10), datetime(2026, 5, 4, 12))
    assert owed(store, "choir", 2026, 5) == 0


if __name__ == "__main__":
    globals()[sys.argv[1]]()
