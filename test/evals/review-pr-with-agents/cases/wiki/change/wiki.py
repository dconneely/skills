"""What the web server calls. A reader is a name, or None for a visitor."""

from access import can_read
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
        if page is None or not can_read(page, reader, self.members):
            return "<p>There is no such page.</p>"
        return render(self.pages, page, reader, self.members)

    def edit(self, title, text, author, private=None):
        """Write a page. A page that exists stays as private as it was unless private is given."""
        self.check_member(author)
        page = self.pages.get(title)
        if page:
            page.text = text
        else:
            page = Page(title, text)
            self.pages.put(page)
        if private is not None:
            page.private = private
        self.history.record(Change(page.title, author, text))

    def rename(self, title, new_title, author):
        self.check_member(author)
        page, taken = self.pages.get(title), self.pages.get(new_title)
        if page is None:
            raise KeyError(title)
        if taken and taken is not page:
            raise ValueError(f"there is a page called {taken.title}")
        self.pages.rename(page, new_title)

    def front(self, reader):
        return feed(self, reader)

    def find(self, words, reader):
        return search(self.pages, words, reader, self.members)

    def check_member(self, name):
        if name not in self.members:
            raise NotAllowed(name)
