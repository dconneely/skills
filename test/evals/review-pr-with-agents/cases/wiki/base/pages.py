"""The pages."""

from dataclasses import dataclass


@dataclass
class Page:
    title: str
    text: str


def key(title):
    """The form in which titles are compared."""
    return " ".join(title.split()).casefold()


class Pages:
    def __init__(self):
        self.pages = {}

    def get(self, title):
        """A page, or None."""
        return self.pages.get(key(title))

    def put(self, page):
        self.pages[key(page.title)] = page

    def all(self):
        return sorted(self.pages.values(), key=lambda page: key(page.title))
