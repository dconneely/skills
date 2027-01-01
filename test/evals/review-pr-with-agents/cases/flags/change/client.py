"""What the application calls."""

from decide import decide


class Client:
    def __init__(self, store):
        self.store = store
        self.answers = {}  # {(flag, user): whether the user has it}
        store.listeners.append(self.changed)

    def enabled(self, name, user):
        if (name, user) not in self.answers:
            self.answers[name, user] = decide(self.store.flag(name), user, self.store.segments)
        return self.answers[name, user]

    def changed(self, kind, name):
        """Forget the answers that a change makes out of date."""
        if kind == "flag":
            self.answers = {key: has for key, has in self.answers.items() if key[0] != name}
