import unittest
from datetime import date, timedelta

from desk import desk_line
from loans import lend


class Lending(unittest.TestCase):
    def setUp(self):
        self.loan = lend("Atlas", "Ada", date(2026, 5, 1))

    def test_desk_line(self):
        self.assertEqual(desk_line(self.loan, self.loan.due + timedelta(days=10)), "Atlas: GBP 2.00 to pay")
