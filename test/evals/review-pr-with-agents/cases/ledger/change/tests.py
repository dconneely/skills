import io
import os
import tempfile
import unittest
from datetime import date

from bank import Refused, deposit, transfer, withdraw
from export import export
from interest import pay_interest
from journal import Journal
from office import charge_fee, correct, enter_cheque
from statement import statement
from storage import load, save

DAY = date(2026, 3, 2)


class Ledger(unittest.TestCase):
    def setUp(self):
        self.journal = Journal()
        self.first = deposit(self.journal, "ada", 90000, DAY)

    def test_transfer(self):
        transfer(self.journal, "ada", "ben", 2500, DAY)
        self.assertEqual(self.journal.balance("ben", DAY), 2500)

    def test_daily_limit(self):
        withdraw(self.journal, "ada", 30000, DAY)
        with self.assertRaises(Refused):
            withdraw(self.journal, "ada", 20001, DAY)

    def test_statement(self):
        withdraw(self.journal, "ada", 1000, date(2026, 4, 3))
        lines = statement(self.journal, "ada", date(2026, 4, 1), date(2026, 4, 30))
        self.assertEqual([line[3] for line in lines], [90000, 89000])

    def test_saved_and_loaded(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "journal.csv")
            save(self.journal, path)
            self.assertEqual(load(path).entries, self.journal.entries)

    def test_export(self):
        file = io.StringIO()
        export(self.journal, file)
        self.assertIn("1,2026-03-02,ada,900.00,Deposit", file.getvalue())

    def test_correction(self):
        correct(self.journal, self.first, DAY)
        self.assertEqual(self.journal.balance("ada", DAY), 0)
        self.assertEqual(self.journal.balance("cash", DAY), 0)

    def test_corrected_once(self):
        correct(self.journal, self.first, DAY)
        with self.assertRaises(Refused):
            correct(self.journal, self.first, DAY)

    def test_late_cheque(self):
        withdraw(self.journal, "ada", 100, date(2026, 3, 20))
        enter_cheque(self.journal, "ada", 500, date(2026, 3, 10), date(2026, 3, 20))
        lines = statement(self.journal, "ada", date(2026, 3, 1), date(2026, 3, 31))
        self.assertEqual([line[3] for line in lines], [0, 90000, 90500, 90400])

    def test_too_late(self):
        with self.assertRaises(Refused):
            charge_fee(self.journal, "ada", 500, date(2026, 1, 10), date(2026, 3, 20))

    def test_interest(self):
        self.assertEqual(pay_interest(self.journal, "ada", date(2026, 4, 1), 3.65), 270)
        self.assertEqual(self.journal.entries[-1].day, date(2026, 4, 30))
