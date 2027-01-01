"""Log the changes."""


class Audit:
    def __init__(self, store, clock):
        self.lines, self.clock = [], clock
        store.listeners.append(self.changed)

    def changed(self, kind, name):
        if kind == "flag":
            self.lines.append(f"{self.clock()} {name} saved")
