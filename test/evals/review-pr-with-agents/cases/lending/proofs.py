"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys
from datetime import date, timedelta

from fees import fee
from loans import lend, renew
from notices import overdue_notice

LOAN = lend("Atlas", "Ada", date(2026, 5, 1))


def A1():
    day = LOAN.due + timedelta(days=60)
    assert f"GBP {fee(LOAN, day):.2f}" in overdue_notice(LOAN, day)


def A2():
    assert fee(LOAN, LOAN.due + timedelta(days=10)) == 2


def A3():
    renew(LOAN)
    renew(LOAN)
    try:
        renew(LOAN)
    except ValueError:
        return
    raise AssertionError("a third renewal")

if __name__ == "__main__":
    globals()[sys.argv[1]]()
