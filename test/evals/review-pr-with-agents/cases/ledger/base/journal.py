"""Every movement of money, as transactions that balance."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Entry:
    number: int  # the transaction, shared by all its entries
    account: str
    pence: int  # above zero into the account, below zero out of it
    day: date
    memo: str


class Journal:
    def __init__(self):
        self.entries = []

    def post(self, day, memo, *moves):
        """Add a transaction made of (account, pence) moves. Return its number."""
        if sum(pence for _, pence in moves):
            raise ValueError("the transaction does not balance")
        if self.entries and day < self.entries[-1].day:
            raise ValueError("the day is before the last entry")
        number = self.entries[-1].number + 1 if self.entries else 1
        self.entries += [Entry(number, account, pence, day, memo) for account, pence in moves]
        return number

    def balance(self, account, day):
        """The balance at the end of a day."""
        return sum(e.pence for e in self.entries if e.account == account and e.day <= day)
