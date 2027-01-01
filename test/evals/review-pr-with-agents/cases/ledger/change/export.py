"""Write the journal for the auditor."""

import csv


def export(journal, file):
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["number", "day", "account", "amount", "memo"])
    for entry in journal.entries:
        writer.writerow([entry.number, entry.day, entry.account, f"{entry.pence / 100:.2f}", entry.memo])
