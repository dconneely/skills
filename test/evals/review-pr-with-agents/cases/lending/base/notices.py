"""Letters to members."""

from fees import fee


def overdue_notice(loan, today):
    owed = fee(loan, today)
    return (f"Dear {loan.member}, {loan.item} was due on {loan.due:%d %B}. "
            f"You owe GBP {owed / 100:.2f} so far.")
