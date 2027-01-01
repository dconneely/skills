"""Fees for late returns."""

from loans import days_late

PENCE_A_DAY = 20


def fee(loan, today):
    """The fee in pence."""
    return days_late(loan, today) * PENCE_A_DAY
