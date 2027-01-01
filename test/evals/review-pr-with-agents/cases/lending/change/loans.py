"""Loans of library items."""

from dataclasses import dataclass
from datetime import date, timedelta

LOAN_DAYS = 21
MAX_RENEWALS = 2


@dataclass
class Loan:
    item: str
    member: str
    due: date
    renewals: int = 0


def lend(item, member, today):
    return Loan(item, member, today + timedelta(days=LOAN_DAYS))


def renew(loan):
    """Extend a loan from the date it is due."""
    if loan.renewals > MAX_RENEWALS:
        raise ValueError("no renewals left")
    loan.due += timedelta(days=LOAN_DAYS)
    loan.renewals += 1


def days_late(loan, today):
    return max(0, (today - loan.due).days)
