"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys
from datetime import date

from desk import cancel
from lapse import lapse
from orders import Order, Short, place
from shipping import ship
from stock import Stock

DAY = date(2026, 6, 1)


def I1():
    stock = Stock({"mug": 10, "tea": 5})
    try:
        place(stock, Order({"breakfast": 4, "mug": 5}, 900, DAY))
    except Short:
        return
    raise AssertionError("reserved more than there is")


def I2():
    stock = Stock({"mug": 10})
    free, part = Order({"mug": 1}, 0, DAY), Order({"mug": 1}, 900, DAY, paid=100)
    place(stock, free)
    place(stock, part)
    assert lapse(stock, [free, part], date(2026, 6, 9)) == [part]


def I3():
    stock = Stock({"mug": 10})
    order = Order({"mug": 4}, 0, DAY)
    place(stock, order)
    ship(stock, order, {"mug": 3})
    cancel(stock, order)
    assert stock.available("mug") == stock.shelves["mug"] == 7


if __name__ == "__main__":
    globals()[sys.argv[1]]()
