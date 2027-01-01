"""Keep the journal in a file."""

import csv
from datetime import date

from journal import Entry, Journal


def save(journal, path):
    with open(path, "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows([e.number, e.account, e.pence, e.day, e.memo] for e in journal.entries)


def load(path):
    journal = Journal()
    with open(path, newline="", encoding="utf-8") as file:
        for number, account, pence, day, memo in csv.reader(file):
            journal.entries.append(Entry(int(number), account, int(pence), date.fromisoformat(day), memo))
    return journal
