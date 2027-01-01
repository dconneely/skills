import unittest
from datetime import datetime, timedelta

from machine import prompt
from receipt import receipt
from tariff import price

NINE = datetime(2026, 5, 4, 9)


def stay(member=False, **length):
    return price(NINE, NINE + timedelta(**length), member)


class Parking(unittest.TestCase):
    def test_free(self):
        self.assertEqual(stay(minutes=15), 0)

    def test_started_hours(self):
        self.assertEqual(stay(hours=2, minutes=5), 450)

    def test_day_limit(self):
        self.assertEqual(stay(hours=11), 900)

    def test_member(self):
        self.assertEqual(stay(member=True, hours=1), 135)

    def test_prompt(self):
        self.assertEqual(prompt(450), "Please pay 4.50")

    def test_receipt(self):
        self.assertEqual(receipt(NINE, NINE + timedelta(hours=1), 135)[2], "Paid GBP 1.35")
