"""What the clubs owe."""

from collections import Counter

PENCE_AN_HOUR = {"hall": 2400, "studio": 1500, "kitchen": 900}


def hours(store, year, month):
    """The hours that each club has confirmed in a month, by (club, room)."""
    total = Counter()
    for booking in store.all():
        if booking.status != "cancelled" and (booking.start.year, booking.start.month) == (year, month):
            total[booking.club, booking.room] += (booking.end - booking.start).total_seconds() / 3600
    return total


def owed(store, club, year, month):
    """What a club owes for a month, in pence."""
    return round(sum(n * PENCE_AN_HOUR[room] for (who, room), n in hours(store, year, month).items() if who == club))
