"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import os
import sys
import tempfile
from datetime import date

from bank import Refused, deposit, withdraw
from journal import Journal
from office import correct, enter_cheque
from statement import statement
from storage import load, save

DAY = date(2026, 3, 2)


def G1():
    journal = Journal()
    deposit(journal, "ada", 90000, DAY)
    deposit(journal, "ada", 45000, DAY)
    mistake = deposit(journal, "ada", 45000, DAY)
    correct(journal, mistake, DAY)
    try:
        withdraw(journal, "ada", 20000, DAY)
        works = True
    except Refused:
        works = False
    assert works


def G2():
    journal = Journal()
    deposit(journal, "ada", 1000, DAY)
    deposit(journal, "ada", 1000, date(2026, 4, 5))
    enter_cheque(journal, "ada", 500, date(2026, 3, 30), date(2026, 4, 6))
    lines = statement(journal, "ada", date(2026, 4, 1), date(2026, 4, 30))
    assert lines[-1][3] == journal.balance("ada", date(2026, 4, 30)) == 2500


def G3():
    journal = Journal()
    number = deposit(journal, "ada", 1000, DAY)
    correct(journal, number, DAY)
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "journal.csv")
        save(journal, path)
        journal = load(path)
    try:
        correct(journal, number, DAY)
    except Refused:
        return
    raise AssertionError("corrected twice")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
