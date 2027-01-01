"""The flags and the segments of users."""

from dataclasses import dataclass, field


@dataclass
class Flag:
    name: str
    owner: str
    on: bool = False  # for everyone
    users: set = field(default_factory=set)  # who have it while it is off
    segments: set = field(default_factory=set)  # whose users have it while it is off
    percent: int = 0  # of all users, who have it while it is off


class Store:
    def __init__(self):
        self.flags = {}
        self.segments = {}  # {name: users}
        self.listeners = []  # each is called with (kind, name)

    def flag(self, name):
        return self.flags[name]

    def save(self, flag):
        if not 0 <= flag.percent <= 100:
            raise ValueError("a percentage is from 0 to 100")
        unknown = flag.segments - self.segments.keys()
        if unknown:
            raise ValueError(f"no such segments: {sorted(unknown)}")
        self.flags[flag.name] = flag
        self.tell("flag", flag.name)

    def save_segment(self, name, users):
        self.segments[name] = frozenset(users)
        self.tell("segment", name)

    def delete_segment(self, name):
        used = sorted(f.name for f in self.flags.values() if name in f.segments)
        if used:
            raise ValueError(f"the segment is used by {used}")
        del self.segments[name]
        self.tell("segment", name)

    def tell(self, kind, name):
        for listener in self.listeners:
            listener(kind, name)
