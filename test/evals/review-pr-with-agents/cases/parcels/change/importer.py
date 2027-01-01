"""Import a file of events."""

import norrland
import swift
from progress import lines_done, set_lines_done

BATCH = 500
CARRIERS = {"swift": swift.parse, "norrland": norrland.parse}


def import_file(store, lines, carrier="swift", name=None):
    """Save the new events of a file. Return how many there were.

    With a name, the import goes on from where an earlier one of that file stopped.
    """
    parse, lines = CARRIERS[carrier], list(lines)
    saved = 0
    for start in range(lines_done(store.db, name) if name else 0, len(lines), BATCH):
        batch = lines[start:start + BATCH]
        events = new_events(store, [parse(line) for line in batch if line.strip()])
        with store.db:  # the place in the file and the events are saved together
            if name:
                set_lines_done(store.db, name, start + len(batch))
            store.add(events)
        saved += len(events)
    return saved


def new_events(store, events):
    """Leave out comments, and events that were sent before."""
    found, known = [], {}
    for event in events:
        if event is None:
            continue
        if event.parcel not in known:
            known[event.parcel] = {(e.code, e.place) for e in store.events(event.parcel)}
        if (event.code, event.place) not in known[event.parcel]:
            known[event.parcel].add((event.code, event.place))
            found.append(event)
    return found
