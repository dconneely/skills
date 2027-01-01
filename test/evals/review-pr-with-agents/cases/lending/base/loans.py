"""Loans of library items."""

from dataclasses import dataclass
from datetime import date, timedelta

LOAN_DAYS = 21


@dataclass
class Loan:
    item: str
    member: str
    due: date


def lend(item, member, today):
    return Loan(item, member, today + timedelta(days=LOAN_DAYS))


def days_late(loan, today):
    return max(0, (today - loan.due).days)
