"""Print an account for a period."""


def opening(journal, account, start):
    """The balance before the first day of a period."""
    total = 0
    for entry in journal.entries:
        if entry.day >= start:
            break
        if entry.account == account:
            total += entry.pence
    return total


def statement(journal, account, start, end):
    """Lines of (day, memo, pence, balance), after one for the opening balance."""
    total = opening(journal, account, start)
    lines = [(start, "Opening balance", 0, total)]
    inside = [e for e in journal.entries if e.account == account and start <= e.day <= end]
    for entry in sorted(inside, key=lambda e: e.day):
        total += entry.pence
        lines.append((entry.day, entry.memo, entry.pence, total))
    return lines
