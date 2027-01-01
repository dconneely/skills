"""An index of notes."""


class Index:
    def __init__(self):
        self.notes = {}
        self.answers = {}

    def add(self, name, text, lang="en"):
        self.notes[name] = (text.lower(), lang)
        self.answers.clear()

    def remove(self, name):
        self.notes.pop(name, None)

    def find(self, word, lang=None):
        """The names of the notes that hold the word, in one language or in any."""
        word = word.lower()
        key = word
        if key not in self.answers:
            self.answers[key] = [name for name, (text, note_lang) in self.notes.items()
                                 if word in text and lang in (None, note_lang)]
        return self.answers[key]
