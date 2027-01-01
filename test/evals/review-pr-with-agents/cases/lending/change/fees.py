"""Fees for late returns."""

from decimal import Decimal

from loans import days_late

GRACE_DAYS = 3
POUNDS_A_DAY = Decimal("0.20")
MAX_FEE = Decimal("5.00")


def fee(loan, today):
    """The fee in pounds."""
    late = days_late(loan, today)
    if late <= GRACE_DAYS:
        return Decimal("0.00")
    return min((late - GRACE_DAYS) * POUNDS_A_DAY, MAX_FEE)
