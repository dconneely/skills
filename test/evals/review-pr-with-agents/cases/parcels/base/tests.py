import unittest

from importer import import_file
from status import attention, status
from store import Store

FILE = """P1,COLLECTED,2026-05-01T08:30:00Z,Leeds
P1,HUB,2026-05-01T19:00:00Z,York
P2,COLLECTED,2026-05-01T08:31:00Z,Leeds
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
        import_file(self.store, [f"P2,ON VAN,2026-05-0{day}T07:00:00Z,York" for day in (2, 3)])
        self.assertEqual(attention(self.store), ["P2"])
