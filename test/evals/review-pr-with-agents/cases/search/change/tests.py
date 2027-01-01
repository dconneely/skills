import unittest

from index import Index
from views import results_page


class Search(unittest.TestCase):
    def setUp(self):
        self.index = Index()
        for name in ("c", "a", "b"):
            self.index.add(name, "Tide tables")
        self.index.add("d", "Amserlen tide", lang="cy")

    def test_find(self):
        self.assertEqual(sorted(self.index.find("TIDE")), ["a", "b", "c", "d"])

    def test_find_in_one_language(self):
        self.assertEqual(self.index.find("tide", lang="cy"), ["d"])

    def test_keeps_an_answer(self):
        self.index.find("tide")
        self.assertIn("tide", str(self.index.answers))

    def test_a_new_note_is_found(self):
        self.index.find("tide")
        self.index.add("e", "Tide")
        self.assertIn("e", self.index.find("tide"))

    def test_results_page(self):
        self.assertEqual(results_page(self.index, "tide"), (["a", "b"], 2))
