"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys
from datetime import date

from report import summary, yearly_average

LINES = ["2026-05-01,1", "2026-05-02,4"]


def F1():
    assert yearly_average([["2026-05-01,1"], ["2026-06-01,5", "2026-06-02,5", "2026-06-03,5"]]) == 4


def F2():
    assert summary(LINES)["highest"] == 4


def F3():
    assert summary(LINES, end=date(2026, 5, 2))["total"] == 5

if __name__ == "__main__":
    globals()[sys.argv[1]]()
