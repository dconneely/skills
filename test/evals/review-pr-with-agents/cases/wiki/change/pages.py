"""The pages."""

from dataclasses import dataclass


@dataclass
class Page:
    title: str
    text: str
    private: bool = False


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

    def rename(self, page, title):
        """Give a page another title, and change the links to it in all pages."""
        old = page.title
        del self.pages[key(old)]
        page.title = title
        self.put(page)
        for other in self.pages.values():
            other.text = other.text.replace(f"[[{old}]]", f"[[{title}]]")

    def all(self):
        return sorted(self.pages.values(), key=lambda page: key(page.title))
