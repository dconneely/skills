import unittest

from client import Client
from store import Store
from sync import sync

PAGES = {None: {"entries": [{"id": 1}, {"id": 2}], "next": "b"}, "b": {"entries": [{"id": 3}], "next": None}}


class Sync(unittest.TestCase):
    def test_copies_every_page(self):
        store = Store()
        sync(Client(lambda cursor: (200, PAGES[cursor])), store)
        self.assertEqual(sorted(store.entries), [1, 2, 3])
