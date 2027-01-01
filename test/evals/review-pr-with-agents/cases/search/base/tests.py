import unittest

from index import Index
from views import results_page


class Search(unittest.TestCase):
    def setUp(self):
        self.index = Index()
        for name in ("c", "a", "b"):
            self.index.add(name, "Tide tables")

    def test_find(self):
        self.assertEqual(sorted(self.index.find("TIDE")), ["a", "b", "c"])

    def test_results_page(self):
        self.assertEqual(results_page(self.index, "tide"), (["a", "b"], 1))
