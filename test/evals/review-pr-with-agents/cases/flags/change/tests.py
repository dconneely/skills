import unittest

from audit import Audit
from buckets import group
from client import Client
from preview import compare, reach
from store import Flag, Store

USERS = [f"user{n}" for n in range(1000)]


class Flags(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.client = Client(self.store)
        self.store.save_segment("staff", {"ada", "ben"})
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
        self.store.save_segment("staff", {"ada"})
        self.assertEqual(audit.lines, ["09:00 beta saved", "09:00 segment staff saved"])

    def test_groups_are_even(self):
        self.assertAlmostEqual(sum(group("x", u) == "a" for u in USERS), 500, delta=60)

    def test_segment(self):
        self.store.save(Flag("dark", "web", segments={"staff"}))
        self.assertTrue(self.client.enabled("dark", "ada"))
        self.assertFalse(self.client.enabled("dark", "cat"))

    def test_segment_in_use(self):
        self.store.save(Flag("dark", "web", segments={"staff"}))
        with self.assertRaises(ValueError):
            self.store.delete_segment("staff")

    def test_percentage(self):
        self.store.save(Flag("dark", "web", percent=30))
        some = {u for u in USERS if self.client.enabled("dark", u)}
        self.assertAlmostEqual(len(some), 300, delta=60)
        self.store.save(Flag("dark", "web", percent=60))
        self.assertTrue(all(self.client.enabled("dark", u) for u in some))

    def test_preview(self):
        self.store.save(Flag("dark", "web", segments={"staff"}))
        self.assertEqual(reach(self.store, "dark", ["ada", "ben", "cat"]), 2)
        self.assertEqual(reach(self.store, "dark", ["ada", "ben", "cat"], without={"staff"}), 0)
        self.assertEqual(compare(self.store, "dark", ["cat"], [0]), ["0%: 0 of 1"])
