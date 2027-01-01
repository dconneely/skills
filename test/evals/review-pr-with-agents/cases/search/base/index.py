"""An index of notes."""


class Index:
    def __init__(self):
        self.notes = {}

    def add(self, name, text):
        self.notes[name] = text.lower()

    def remove(self, name):
        self.notes.pop(name, None)

    def find(self, word):
        word = word.lower()
        return [name for name, text in self.notes.items() if word in text]
