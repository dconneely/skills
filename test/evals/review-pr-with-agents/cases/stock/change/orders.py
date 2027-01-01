"""Take orders."""

from dataclasses import dataclass, field
from datetime import date

from bundles import parts


class Short(Exception):
    """There is not enough stock."""


@dataclass
class Order:
    lines: dict  # what the customer asked for: {sku: number}
    total: int  # in pence
    placed: date
    paid: int = 0  # in pence
    status: str = "open"  # or "sent", "cancelled" or "lapsed"
    picks: dict = field(default_factory=dict)  # what the warehouse takes off the shelves
    sent: dict = field(default_factory=dict)  # the part of the picks that has gone out


def place(stock, order):
    """Reserve the stock for an order, or raise Short and reserve nothing."""
    wanted = [part for sku, n in order.lines.items() for part in parts(sku, n)]
    short = [sku for sku, n in wanted if n > stock.available(sku)]
    if short:
        raise Short(short)
    for sku, n in wanted:
        stock.reserve(sku, n)
        order.picks[sku] = order.picks.get(sku, 0) + n


def left(order):
    """What has still to go out: {sku: number}."""
    rest = {sku: n - order.sent.get(sku, 0) for sku, n in order.picks.items()}
    return {sku: n for sku, n in rest.items() if n}
