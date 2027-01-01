# rooms

Bookings for the rooms of a community centre.

- `desk.py` is what the desk uses. Two bookings of a room never overlap, and one can start at the
  moment another ends.
- `store.py` keeps the bookings, and `billing.py` works out what each club owes.
- `board.py` prints the sheet that is pinned to each door.
