import unittest

from audit import newest
from export import lines
from report import total
from run import run


class Rows(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(), 8)

    def test_lines(self):
        self.assertEqual(lines(), ["ada,3", "ben,5"])

    def test_newest(self):
        self.assertEqual(newest(), ("ben", 5))

    def test_run(self):
        self.assertEqual(run("total"), 8)
