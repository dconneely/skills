"""The flags."""

from dataclasses import dataclass, field


@dataclass
class Flag:
    name: str
    owner: str
    on: bool = False  # for everyone
    users: set = field(default_factory=set)  # who have it while it is off


class Store:
    def __init__(self):
        self.flags = {}
        self.listeners = []  # each is called with (kind, name)

    def flag(self, name):
        return self.flags[name]

    def save(self, flag):
        self.flags[flag.name] = flag
        self.tell("flag", flag.name)

    def tell(self, kind, name):
        for listener in self.listeners:
            listener(kind, name)
