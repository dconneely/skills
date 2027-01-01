"""Interest on savings."""

from datetime import timedelta
from fractions import Fraction

INTEREST = "interest"


def month_days(year_month):
    """Every day of the month that a day is in."""
    day = year_month.replace(day=1)
    while day.month == year_month.month:
        yield day
        day += timedelta(days=1)


def earned(journal, account, month, percent):
    """A month's interest in pence, rounded down, on the balance at the end of each day."""
    total = sum(max(0, journal.balance(account, day)) for day in month_days(month))
    return int(total * Fraction(str(percent)) / 100 / 365)


def pay_interest(journal, account, month, percent):
    """Pay a month's interest on its last day. Return the pence paid."""
    pence = earned(journal, account, month, percent)
    if pence:
        *_, last = month_days(month)
        journal.post(last, f"Interest for {month:%Y-%m}", (INTEREST, -pence), (account, pence))
    return pence
