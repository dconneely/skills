import unittest
from datetime import date, datetime

from billing import owed
from board import sheet
from desk import Clash, Desk
from store import Store


def at(day, hour):
    return datetime(2026, 5, day, hour)


class Rooms(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.desk = Desk(self.store)
        self.first = self.desk.book("chess", "hall", at(4, 10), at(4, 12))

    def test_overlap(self):
        with self.assertRaises(Clash):
            self.desk.book("choir", "hall", at(4, 11), at(4, 13))
        self.desk.book("choir", "hall", at(4, 12), at(4, 13))

    def test_cancelled_room_is_free(self):
        self.desk.cancel(self.first)
        self.desk.book("choir", "hall", at(4, 10), at(4, 12))

    def test_owed(self):
        self.assertEqual(owed(self.store, "chess", 2026, 5), 4800)

    def test_sheet(self):
        self.assertEqual(sheet(self.store, "hall", date(2026, 5, 4)), "hall on 04 May\n10:00-12:00 chess")
