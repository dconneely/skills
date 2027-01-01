import unittest
from datetime import date, timedelta
from decimal import Decimal

from desk import desk_line
from fees import fee
from loans import lend, renew


class Lending(unittest.TestCase):
    def setUp(self):
        self.loan = lend("Atlas", "Ada", date(2026, 5, 1))

    def after(self, days):
        return self.loan.due + timedelta(days=days)

    def test_no_fee_in_the_first_days(self):
        self.assertEqual(fee(self.loan, self.after(3)), 0)

    def test_fee_has_a_limit(self):
        self.assertEqual(fee(self.loan, self.after(100)), Decimal("5.00"))

    def test_desk_line(self):
        self.assertEqual(desk_line(self.loan, self.after(60)), "Atlas: GBP 5.00 to pay")

    def test_renewal_runs_from_the_due_date(self):
        due = self.loan.due
        renew(self.loan)
        self.assertEqual(self.loan.due, due + timedelta(days=21))
