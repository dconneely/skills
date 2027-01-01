"""Help for customers."""


def cancel(stock, order):
    """Cancel an order that is still open. Return the pence to pay back."""
    if order.status != "open":
        raise ValueError("the order is not open")
    for sku, n in order.picks.items():
        stock.release(sku, n)
    order.status = "cancelled"
    return order.paid
