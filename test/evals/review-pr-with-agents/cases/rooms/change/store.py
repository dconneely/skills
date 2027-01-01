"""Keep the bookings."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from itertools import count


@dataclass
class Booking:
    club: str
    room: str
    start: datetime
    end: datetime
    status: str = "confirmed"  # or "held" or "cancelled"
    id: int = 0  # given by the store


class Store:
    def __init__(self):
        self.bookings = {}
        self.days = defaultdict(list)  # the IDs for each (room, date)
        self.ids = count(1)

    def add(self, booking):
        booking.id = booking.id or next(self.ids)
        self.bookings[booking.id] = booking
        self.days[booking.room, booking.start.date()].append(booking.id)
        return booking.id

    def remove(self, booking_id):
        booking = self.bookings.pop(booking_id)
        self.days[booking.room, booking.start.date()].remove(booking_id)

    def get(self, booking_id):
        return self.bookings[booking_id]

    def on(self, room, day):
        """The bookings of a room on a day, earliest first."""
        return sorted((self.bookings[i] for i in self.days[room, day]), key=lambda b: b.start)

    def all(self):
        return list(self.bookings.values())
