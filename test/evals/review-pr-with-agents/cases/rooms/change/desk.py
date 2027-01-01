"""What the desk can do."""

from repeat import monthly
from store import Booking

ROOMS = ("hall", "studio", "kitchen")


class Clash(Exception):
    pass


class Desk:
    def __init__(self, store):
        self.store = store

    def book(self, club, room, start, end, status="confirmed"):
        self.check(room, start, end)
        return self.store.add(Booking(club, room, start, end, status))

    def book_monthly(self, club, room, start, end, times):
        """Book a room once a month. Return the IDs."""
        starts = monthly(start, times)
        for day in starts:
            self.check(room, day, day + (end - start))
        return [self.store.add(Booking(club, room, day, day + (end - start))) for day in starts]

    def hold(self, club, room, start, end):
        return self.book(club, room, start, end, "held")

    def confirm(self, booking_id):
        booking = self.store.get(booking_id)
        if booking.status != "held":
            raise ValueError("only a hold can be confirmed")
        booking.status = "confirmed"

    def release(self, booking_id):
        booking = self.store.get(booking_id)
        if booking.status != "held":
            raise ValueError("only a hold can be released")
        self.store.remove(booking_id)

    def cancel(self, booking_id):
        self.store.get(booking_id).status = "cancelled"

    def move(self, booking_id, start, room=None):
        """Move a booking to another time, and to another room if one is given. Its length stays."""
        booking = self.store.get(booking_id)
        if booking.status == "cancelled":
            raise ValueError("the booking was cancelled")
        room = room or booking.room
        end = start + (booking.end - booking.start)
        self.check(room, start, end, skip=booking_id)
        booking.room, booking.start, booking.end = room, start, end

    def check(self, room, start, end, skip=None):
        """Refuse a time that is taken. A booking being moved does not clash with itself."""
        if room not in ROOMS:
            raise ValueError(f"no room called {room}")
        if start >= end or start.date() != end.date():
            raise ValueError("a booking starts and ends on one day")
        for other in self.store.on(room, start.date()):
            if other.id == skip or other.status == "cancelled":
                continue
            if start < other.end and other.start < end:
                raise Clash(f"{other.club} has the {room} from {other.start:%H:%M}")
