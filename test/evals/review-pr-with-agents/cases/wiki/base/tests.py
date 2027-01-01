import unittest

from links import backlinks
from wiki import NotAllowed, Site


class Wiki(unittest.TestCase):
    def setUp(self):
        self.site = Site(["ada", "ben"])
        self.site.edit("Club rules", "Be kind. See [[Fees]].", "ada")

    def test_view(self):
        self.assertEqual(self.site.view("club  RULES", None),
                         '<p>Be kind. See <a href="/Fees" class="missing">Fees</a>.</p>')

    def test_members_edit(self):
        with self.assertRaises(NotAllowed):
            self.site.edit("Fees", "None", "eve")

    def test_history(self):
        self.site.edit("club rules", "Be very kind.", "ben")
        self.assertEqual([c.author for c in self.site.history.of("Club rules")], ["ada", "ben"])

    def test_backlinks(self):
        self.assertEqual([p.title for p in backlinks(self.site.pages, "fees")], ["Club rules"])

    def test_front_and_find(self):
        self.assertEqual(self.site.front(None), ["Club rules, by ada: Be kind. See [[Fees]]."])
        self.assertEqual(self.site.find("kind rules", None), ["Club rules"])
