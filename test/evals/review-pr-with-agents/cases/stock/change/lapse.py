"""Put the stock of unpaid orders back on sale."""

from datetime import timedelta

DAYS_TO_PAY = 3


def lapse(stock, orders, today):
    """Close the open orders that were not paid for in time. Return them."""
    late = [o for o in orders
            if o.status == "open" and not o.paid and today > o.placed + timedelta(days=DAYS_TO_PAY)]
    for order in late:
        for sku, n in order.picks.items():
            stock.release(sku, n)
        order.status = "lapsed"
    return late
