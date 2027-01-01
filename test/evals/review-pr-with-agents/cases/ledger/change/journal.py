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
        self.corrected = set()

    def post(self, day, memo, *moves):
        """Add a transaction made of (account, pence) moves. Return its number."""
        if sum(pence for _, pence in moves):
            raise ValueError("the transaction does not balance")
        number = self.entries[-1].number + 1 if self.entries else 1
        self.entries += [Entry(number, account, pence, day, memo) for account, pence in moves]
        return number

    def reverse(self, number, day):
        """Post the opposite of a transaction. Return the number of the new one."""
        moves = [(e.account, -e.pence) for e in self.entries if e.number == number]
        if not moves:
            raise KeyError(number)
        if number in self.corrected:
            raise ValueError("the transaction was corrected before")
        self.corrected.add(number)
        return self.post(day, f"Correction of {number}", *moves)

    def balance(self, account, day):
        """The balance at the end of a day."""
        return sum(e.pence for e in self.entries if e.account == account and e.day <= day)
