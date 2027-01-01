import unittest

from links import backlinks
from wiki import NotAllowed, Site

NO_PAGE = "<p>There is no such page.</p>"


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

    def test_private_page(self):
        self.site.edit("Alarm", "The code is 0000.", "ada", private=True)
        self.site.edit("Alarm", "The code is 1111.", "ben")
        self.assertEqual(self.site.view("Alarm", None), NO_PAGE)
        self.assertEqual(self.site.find("code", None), [])
        self.assertEqual(self.site.view("Alarm", "ada"), "<p>The code is 1111.</p>")
        self.assertEqual(self.site.find("code", "ada"), ["Alarm"])

    def test_rename(self):
        self.site.edit("Fees", "None", "ada")
        self.site.rename("Fees", "Costs", "ben")
        self.assertEqual(self.site.view("Fees", None), NO_PAGE)
        self.assertEqual(self.site.view("Club rules", None), '<p>Be kind. See <a href="/Costs">Costs</a>.</p>')

    def test_rename_to_a_title_in_use(self):
        self.site.edit("Fees", "None", "ada")
        with self.assertRaises(ValueError):
            self.site.rename("Fees", "club rules", "ada")

    def test_include(self):
        self.site.edit("Notice", "Closed in <August>.", "ada")
        self.site.edit("Home", "Welcome. {{notice}}{{Nothing}}", "ada")
        self.assertEqual(self.site.view("Home", None), "<p>Welcome. Closed in &lt;August&gt;.</p>")

    def test_include_of_itself_or_a_private_page(self):
        self.site.edit("Alarm", "The code is 1111.", "ada", private=True)
        self.site.edit("Home", "Welcome. {{HOME}}{{Alarm}}", "ada")
        self.assertEqual(self.site.view("Home", None), "<p>Welcome.</p>")
