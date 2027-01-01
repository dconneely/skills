import unittest
from datetime import datetime, timedelta

from machine import prompt
from tariff import price

NINE = datetime(2026, 5, 4, 9)


def stay(**length):
    return price(NINE, NINE + timedelta(**length))


class Parking(unittest.TestCase):
    def test_free(self):
        self.assertEqual(stay(minutes=15), 0)

    def test_started_hours(self):
        self.assertEqual(stay(hours=2, minutes=5), 450)

    def test_prompt(self):
        self.assertEqual(prompt(450), "Please pay 4.50")
