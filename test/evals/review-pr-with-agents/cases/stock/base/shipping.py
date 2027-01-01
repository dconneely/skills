"""Send orders."""

from payments import settled


def ship(stock, order):
    """Send an order. Return what goes in the parcel."""
    if order.status != "open" or not settled(order):
        raise ValueError("the order is not ready to send")
    for sku, n in order.picks.items():
        stock.take(sku, n)
    order.status = "sent"
    return dict(order.picks)
