import unittest
from datetime import date

from buying import to_buy
from desk import cancel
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
