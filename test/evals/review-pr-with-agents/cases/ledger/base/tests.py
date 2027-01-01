import io
import os
import tempfile
import unittest
from datetime import date

from bank import Refused, deposit, transfer, withdraw
from export import export
from journal import Journal
from statement import statement
from storage import load, save

DAY = date(2026, 3, 2)


class Ledger(unittest.TestCase):
    def setUp(self):
        self.journal = Journal()
        deposit(self.journal, "ada", 90000, DAY)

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
        self.assertIn("2026-03-02,ada,900.00,Deposit", file.getvalue())
