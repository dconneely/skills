"""Log the changes."""


class Audit:
    def __init__(self, store, clock):
        self.lines, self.clock = [], clock
        store.listeners.append(self.changed)

    def changed(self, kind, name):
        label = name if kind == "flag" else f"{kind} {name}"
        self.lines.append(f"{self.clock()} {label} saved")
