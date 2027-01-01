"""Answer questions about parcels."""

import codes

TEXT = {codes.TAKEN: "On its way", codes.DEPOT: "At the {place} depot", codes.OUT: "Out for delivery",
        codes.FAILED: "We missed you", codes.DONE: "Delivered"}


def status(store, parcel):
    """What to tell the customer now."""
    events = store.events(parcel)
    if not events:
        return "Not known yet"
    return TEXT[events[-1].code].format(place=events[-1].place)


def attention(store, tries=2):
    """The parcels that were out for delivery at least this many times and are not delivered."""
    found = []
    for parcel in store.parcels():
        seen = [event.code for event in store.events(parcel)]
        if seen.count(codes.OUT) >= tries and codes.DONE not in seen:
            found.append(parcel)
    return found
