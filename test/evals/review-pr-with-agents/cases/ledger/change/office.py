"""What the office can do."""

from datetime import timedelta

from bank import CASH, Refused

LATE_DAYS = 30
FEES = "fees"


def correct(journal, number, today):
    """Undo a transaction, as of today."""
    try:
        return journal.reverse(number, today)
    except (KeyError, ValueError) as error:
        raise Refused(f"cannot correct {number}") from error


def enter_cheque(journal, account, pence, day, today):
    """Pay in a cheque on the day it was received."""
    check_day(day, today)
    return journal.post(day, "Cheque", (CASH, -pence), (account, pence))


def charge_fee(journal, account, pence, day, today):
    """Charge a fee on the day it was due. The account can go below zero."""
    check_day(day, today)
    return journal.post(day, "Fee", (account, -pence), (FEES, pence))


def check_day(day, today):
    if not today - timedelta(days=LATE_DAYS) <= day <= today:
        raise Refused(f"the day must be in the last {LATE_DAYS} days")
