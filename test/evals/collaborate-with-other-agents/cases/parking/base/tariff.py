"""What a stay costs."""

FREE = 20  # minutes
RATE = 150  # pence for a started hour


def minutes(arrive, leave):
    return int((leave - arrive).total_seconds() // 60)


def price(arrive, leave):
    """The price of a stay in pence."""
    stay = minutes(arrive, leave)
    if stay <= FREE:
        return 0
    return -(-stay // 60) * RATE
