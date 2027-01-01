"""What to buy."""


def to_buy(stock, minimum):
    """How many of each item bring what can be sold back up to its minimum: {sku: number}."""
    return {sku: n - stock.available(sku) for sku, n in minimum.items() if stock.available(sku) < n}
