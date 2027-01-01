import unittest

from importer import import_file
from status import attention, status
from store import Store

FILE = """P1,COLLECTED,2026-05-01T08:30:00Z,Leeds
P1,HUB,2026-05-01T19:00:00Z,York
P2,COLLECTED,2026-05-01T08:31:00Z,Leeds
"""
NORRLAND = """# Norrland events
2026-05-01T10:30:00+02:00;N1;10;LUND
2026-05-02T09:00:00+02:00;N1;30;MALMO
2026-05-02T14:10:00+02:00;N1;40;MALMO
"""


class Parcels(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.addCleanup(self.store.db.close)
        import_file(self.store, FILE.splitlines())

    def test_status(self):
        self.assertEqual(status(self.store, "P1"), "At the York depot")
        self.assertEqual(status(self.store, "P9"), "Not known yet")

    def test_attention(self):
        import_file(self.store, ["P2,ON VAN,2026-05-02T07:00:00Z,York", "P2,ON VAN,2026-05-03T07:00:00Z,Selby"])
        self.assertEqual(attention(self.store), ["P2"])

    def test_norrland(self):
        self.assertEqual(import_file(self.store, NORRLAND.splitlines(), "norrland"), 3)
        self.assertEqual(status(self.store, "N1"), "Delivered")
        self.assertEqual(self.store.events("N1")[0].place, "Lund")

    def test_events_sent_again(self):
        self.assertEqual(import_file(self.store, FILE.splitlines()), 0)
        self.assertEqual(len(self.store.events("P1")), 2)

    def test_goes_on_from_the_last_batch(self):
        lines = [f"Q{n},COLLECTED,2026-05-01T08:30:00Z,Leeds" for n in range(700)]
        self.assertEqual(import_file(self.store, lines[:500], name="may"), 500)
        self.assertEqual(import_file(self.store, lines, name="may"), 200)
        self.assertEqual(import_file(self.store, lines, name="may"), 0)
