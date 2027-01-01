# rooms

Bookings for the rooms of a community centre.

- `desk.py` is what the desk uses. Two bookings of a room never overlap, and one can start at the
  moment another ends.
- `store.py` keeps the bookings, and `billing.py` works out what each club owes.
- `board.py` prints the sheet that is pinned to each door.
- `repeat.py` works out the days of a booking that is repeated.

A hold keeps a room for a club until the desk confirms or releases it. Nobody else can book the room
meanwhile, and the sheet shows it with a question mark.

A monthly booking is on the same day of each month, or on the last day of a month that is too short.
Either every date is booked or, if one clashes, none is.
