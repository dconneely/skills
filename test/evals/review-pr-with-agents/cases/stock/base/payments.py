"""What customers pay."""


def pay(order, pence):
    """Record a payment, which can be for a part of the total."""
    if pence <= 0 or order.paid + pence > order.total:
        raise ValueError("not an amount that is owed")
    order.paid += pence


def settled(order):
    """Whether nothing is owed. A replacement is free, so it is settled with nothing paid."""
    return order.paid >= order.total
