import unittest

from audit import Audit
from buckets import group
from client import Client
from store import Flag, Store


class Flags(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.client = Client(self.store)
        self.store.save(Flag("dark", "web"))

    def test_off(self):
        self.assertFalse(self.client.enabled("dark", "ada"))

    def test_change_is_seen(self):
        self.client.enabled("dark", "ada")
        self.store.save(Flag("dark", "web", users={"ada"}))
        self.assertTrue(self.client.enabled("dark", "ada"))

    def test_audit(self):
        audit = Audit(self.store, lambda: "09:00")
        self.store.save(Flag("beta", "web"))
        self.assertEqual(audit.lines, ["09:00 beta saved"])

    def test_groups_are_even(self):
        users = [f"user{n}" for n in range(1000)]
        self.assertAlmostEqual(sum(group("x", u) == "a" for u in users), 500, delta=60)
