"""What can happen to a parcel."""

TAKEN = "taken"  # collected from the shop
DEPOT = "depot"  # arrived at a depot, which happens at each one on the way
OUT = "out"  # with a driver, which happens again after each failed delivery
FAILED = "failed"  # nobody was in
DONE = "done"  # delivered

ALL = (TAKEN, DEPOT, OUT, FAILED, DONE)
