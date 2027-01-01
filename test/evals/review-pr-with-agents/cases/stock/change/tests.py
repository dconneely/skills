import unittest
from datetime import date

from buying import to_buy
from desk import cancel
from lapse import lapse
from orders import Order, Short, place
from payments import pay
from shipping import ship
from stock import Stock

DAY = date(2026, 6, 1)


class Shop(unittest.TestCase):
    def setUp(self):
        self.stock = Stock({"mug": 10, "tea": 5})

    def order(self, total=900, **lines):
        order = Order(lines, total, DAY)
        place(self.stock, order)
        return order

    def test_reserves(self):
        self.order(mug=4)
        self.assertEqual(self.stock.available("mug"), 6)
        with self.assertRaises(Short):
            self.order(mug=7)

    def test_ships(self):
        order = self.order(mug=4)
        pay(order, 900)
        self.assertEqual(ship(self.stock, order), {"mug": 4})
        self.assertEqual((self.stock.shelves["mug"], self.stock.available("mug")), (6, 6))

    def test_cancel(self):
        cancel(self.stock, self.order(mug=4))
        self.assertEqual(self.stock.available("mug"), 10)

    def test_to_buy(self):
        self.order(mug=4)
        self.assertEqual(to_buy(self.stock, {"mug": 8, "tea": 5}), {"mug": 2})

    def test_bundle(self):
        order = self.order(breakfast=2)
        self.assertEqual(order.picks, {"mug": 4, "tea": 2})
        self.assertEqual((self.stock.available("mug"), self.stock.available("tea")), (6, 3))

    def test_bundle_is_short_of_a_part(self):
        with self.assertRaises(Short):
            self.order(office=1)
        self.assertEqual(self.stock.available("mug"), 10)

    def test_two_parcels(self):
        order = self.order(mug=4, tea=1)
        pay(order, 900)
        self.assertEqual(ship(self.stock, order, {"mug": 3}), {"mug": 3})
        self.assertEqual(order.status, "open")
        self.assertEqual(ship(self.stock, order), {"mug": 1, "tea": 1})
        self.assertEqual((order.status, self.stock.available("mug")), ("sent", 6))

    def test_parcel_with_too_many(self):
        order = self.order(mug=4)
        pay(order, 900)
        with self.assertRaises(ValueError):
            ship(self.stock, order, {"mug": 5})

    def test_lapses_after_three_days(self):
        unpaid, paid = self.order(mug=4), self.order(mug=1)
        pay(paid, 900)
        self.assertEqual(lapse(self.stock, [unpaid, paid], date(2026, 6, 4)), [])
        self.assertEqual(lapse(self.stock, [unpaid, paid], date(2026, 6, 5)), [unpaid])
        self.assertEqual(self.stock.available("mug"), 9)
