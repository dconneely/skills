"""What a stay costs."""

FREE = 20  # minutes
RATE = 150  # pence for a started hour
DAY_MAX = 900  # pence


def minutes(arrive, leave):
    return int((leave - arrive).total_seconds() // 60)


def price(arrive, leave, member=False):
    """The price of a stay in pence."""
    stay = minutes(arrive, leave)
    if stay <= FREE:
        return 0
    pence = min(-(-stay // 60) * RATE, DAY_MAX)
    if member:
        pence = pence * 90 // 100
    return pence
