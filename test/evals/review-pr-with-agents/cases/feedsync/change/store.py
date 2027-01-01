"""Keep entries by their ID, and the place a sync has reached."""


class Store:
    def __init__(self):
        self.entries = {}
        self.cursor = None

    def add(self, entry):
        self.entries[entry["id"]] = entry
