"""What the counter can do."""

from limits import allowed

CASH = "cash"


class Refused(Exception):
    pass


def deposit(journal, account, pence, day):
    return journal.post(day, "Deposit", (CASH, -pence), (account, pence))


def withdraw(journal, account, pence, day):
    check(journal, account, pence, day)
    return journal.post(day, "Withdrawal", (account, -pence), (CASH, pence))


def transfer(journal, source, target, pence, day):
    check(journal, source, pence, day)
    return journal.post(day, f"Transfer to {target}", (source, -pence), (target, pence))


def check(journal, account, pence, day):
    if pence <= 0:
        raise Refused("the amount must be above zero")
    if journal.balance(account, day) < pence:
        raise Refused("not enough money")
    if not allowed(journal, account, pence, day):
        raise Refused("over the daily limit")
