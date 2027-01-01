"""Keep entries by their ID."""


class Store:
    def __init__(self):
        self.entries = {}

    def add(self, entry):
        self.entries[entry["id"]] = entry
