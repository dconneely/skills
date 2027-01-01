import unittest

from report import total


class Report(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(["2026-05-01,1.5", "", "2026-05-02,2"]), 3.5)
