"""Take orders."""

from dataclasses import dataclass, field
from datetime import date


class Short(Exception):
    """There is not enough stock."""


@dataclass
class Order:
    lines: dict  # what the customer asked for: {sku: number}
    total: int  # in pence
    placed: date
    paid: int = 0  # in pence
    status: str = "open"  # or "sent" or "cancelled"
    picks: dict = field(default_factory=dict)  # what the warehouse takes off the shelves


def place(stock, order):
    """Reserve the stock for an order, or raise Short and reserve nothing."""
    short = [sku for sku, n in order.lines.items() if n > stock.available(sku)]
    if short:
        raise Short(short)
    for sku, n in order.lines.items():
        stock.reserve(sku, n)
    order.picks = dict(order.lines)
