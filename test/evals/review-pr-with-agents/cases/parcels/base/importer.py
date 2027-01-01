"""Import a file of events."""

import swift


def import_file(store, lines):
    """Save the events of a file. Return how many there were."""
    events = [swift.parse(line) for line in lines if line.strip()]
    store.add(events)
    return len(events)
