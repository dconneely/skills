"""What is on the shelves, and what is reserved for orders."""

from collections import Counter


class Stock:
    def __init__(self, shelves):
        self.shelves = Counter(shelves)
        self.reserved = Counter()

    def available(self, sku):
        """What can still be sold."""
        return self.shelves[sku] - self.reserved[sku]

    def reserve(self, sku, n):
        """Keep n for an order. The caller has checked that they are available."""
        self.reserved[sku] += n

    def release(self, sku, n):
        """Put n that were reserved back on sale."""
        self.reserved[sku] -= n

    def take(self, sku, n):
        """Take n that were reserved off the shelf."""
        self.reserved[sku] -= n
        self.shelves[sku] -= n

    def receive(self, sku, n):
        self.shelves[sku] += n
