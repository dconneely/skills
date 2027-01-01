import unittest

from client import Client, FeedError
from store import Store
from sync import sync

PAGES = {None: {"entries": [{"id": 1}, {"id": 2}], "next": "b"}, "b": {"entries": [{"id": 3}], "next": None}}


class Sync(unittest.TestCase):
    def test_copies_every_page(self):
        store = Store()
        sync(Client(lambda cursor: (200, PAGES[cursor])), store)
        self.assertEqual(sorted(store.entries), [1, 2, 3])

    def test_tries_a_server_error_again(self):
        replies, waits = [(503, None), (503, None), (200, PAGES["b"])], []
        page = Client(lambda cursor: replies.pop(0), sleep=waits.append).page("b")
        self.assertEqual((page, waits), (PAGES["b"], [1, 2]))

    def test_gives_up(self):
        with self.assertRaises(FeedError):
            Client(lambda cursor: (503, None), retries=1, sleep=lambda s: None).page(None)

    def test_carries_on_after_a_failed_page(self):
        store, broken = Store(), {"b"}

        def send(cursor):
            return (500, None) if cursor in broken else (200, PAGES[cursor])

        client = Client(send, sleep=lambda s: None)
        with self.assertRaises(FeedError):
            sync(client, store)
        broken.clear()
        sync(client, store)
        self.assertEqual(sorted(store.entries), [1, 2, 3])
