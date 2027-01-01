"""What the desk can do."""

from store import Booking

ROOMS = ("hall", "studio", "kitchen")


class Clash(Exception):
    pass


class Desk:
    def __init__(self, store):
        self.store = store

    def book(self, club, room, start, end):
        self.check(room, start, end)
        return self.store.add(Booking(club, room, start, end))

    def cancel(self, booking_id):
        self.store.get(booking_id).status = "cancelled"

    def check(self, room, start, end):
        if room not in ROOMS:
            raise ValueError(f"no room called {room}")
        if start >= end or start.date() != end.date():
            raise ValueError("a booking starts and ends on one day")
        for other in self.store.on(room, start.date()):
            if other.status != "cancelled" and start < other.end and other.start < end:
                raise Clash(f"{other.club} has the {room} from {other.start:%H:%M}")
