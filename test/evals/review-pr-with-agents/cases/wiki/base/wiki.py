"""What the web server calls. A reader is a name, or None for a visitor."""

from feed import feed
from history import Change, History
from pages import Page, Pages
from render import render
from search import search


class NotAllowed(Exception):
    pass


class Site:
    def __init__(self, members):
        self.members = set(members)
        self.pages = Pages()
        self.history = History()

    def view(self, title, reader):
        page = self.pages.get(title)
        return render(self.pages, page.text) if page else "<p>There is no such page.</p>"

    def edit(self, title, text, author):
        if author not in self.members:
            raise NotAllowed(author)
        page = self.pages.get(title)
        if page:
            page.text = text
        else:
            page = Page(title, text)
            self.pages.put(page)
        self.history.record(Change(page.title, author, text))

    def front(self, reader):
        return feed(self, reader)

    def find(self, words, reader):
        return search(self.pages, words)
