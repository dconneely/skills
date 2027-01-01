import unittest
from datetime import date

from report import average, summary, total, yearly_average

LINES = ["2026-05-01,1.5", "", "2026-05-02,2", "2026-05-03,4"]


class Report(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(LINES), 7.5)

    def test_summary(self):
        self.assertEqual(summary(LINES)["total"], 7.5)

    def test_summary_from_a_day(self):
        self.assertEqual(summary(LINES, start=date(2026, 5, 2))["total"], 6)

    def test_summary_of_nothing(self):
        self.assertEqual(summary([]), {"total": 0, "highest": 0})

    def test_average(self):
        self.assertEqual(average(LINES), 2.5)

    def test_yearly_average(self):
        self.assertEqual(yearly_average([["2026-05-01,1"], [], ["2026-06-01,3"]]), 2)
