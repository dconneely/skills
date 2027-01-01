"""The daily limit on what a customer takes out."""

DAILY = 50000


def taken(journal, account, day):
    """What the customer has taken out of an account on a day."""
    return -sum(e.pence for e in journal.entries if e.account == account and e.day == day and e.pence < 0)


def allowed(journal, account, pence, day):
    return taken(journal, account, day) + pence <= DAILY
