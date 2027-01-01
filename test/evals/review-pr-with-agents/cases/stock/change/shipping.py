"""Send orders."""

from orders import left
from payments import settled


def ship(stock, order, ready=None):
    """Send an order, or only what is ready of it: {sku: number}. Return what goes in the parcel.

    The order stays open until all of it has gone out.
    """
    if order.status != "open" or not settled(order):
        raise ValueError("the order is not ready to send")
    rest = left(order)
    parcel = rest if ready is None else {sku: n for sku, n in ready.items() if n}
    if not parcel or any(not 0 < n <= rest.get(sku, 0) for sku, n in parcel.items()):
        raise ValueError("the parcel does not match the order")
    for sku, n in parcel.items():
        stock.take(sku, n)
        order.sent[sku] = order.sent.get(sku, 0) + n
    if not left(order):
        order.status = "sent"
    return parcel
