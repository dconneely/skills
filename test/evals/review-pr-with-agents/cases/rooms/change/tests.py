import unittest
from datetime import date, datetime

from billing import owed
from board import sheet
from desk import Clash, Desk
from store import Store


def at(day, hour, month=5):
    return datetime(2026, month, day, hour)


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

    def test_hold_keeps_the_room(self):
        self.desk.hold("choir", "studio", at(4, 10), at(4, 12))
        with self.assertRaises(Clash):
            self.desk.book("yoga", "studio", at(4, 11), at(4, 12))
        self.assertEqual(sheet(self.store, "studio", date(2026, 5, 4)), "studio on 04 May\n10:00-12:00 choir?")

    def test_released_room_is_free(self):
        self.desk.release(self.desk.hold("choir", "studio", at(4, 10), at(4, 12)))
        self.desk.book("yoga", "studio", at(4, 11), at(4, 12))

    def test_confirmed_hold(self):
        hold = self.desk.hold("choir", "studio", at(4, 10), at(4, 12))
        self.desk.confirm(hold)
        self.assertEqual(owed(self.store, "choir", 2026, 5), 3000)

    def test_monthly(self):
        ids = self.desk.book_monthly("yoga", "kitchen", at(31, 9), at(31, 10), 2)
        self.assertEqual([self.store.get(i).start for i in ids], [at(31, 9), at(30, 9, 6)])

    def test_monthly_books_all_or_none(self):
        self.desk.book("choir", "kitchen", at(12, 9, 7), at(12, 10, 7))
        with self.assertRaises(Clash):
            self.desk.book_monthly("yoga", "kitchen", at(12, 9), at(12, 10), 3)
        self.assertEqual(len(self.store.all()), 2)

    def test_move(self):
        self.desk.move(self.first, at(4, 11))
        booking = self.store.get(self.first)
        self.assertEqual((booking.start, booking.end), (at(4, 11), at(4, 13)))

    def test_move_to_a_taken_time(self):
        self.desk.book("choir", "hall", at(5, 10), at(5, 12))
        with self.assertRaises(Clash):
            self.desk.move(self.first, at(5, 11))
        self.assertEqual(self.store.get(self.first).start, at(4, 10))
