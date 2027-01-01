"""Links between pages: [[Title]], or [[Title|other words]] to show other words."""

import re

from pages import key

LINK = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def links(text):
    """The pages that a text links to, as keys."""
    return {key(match[1]) for match in LINK.finditer(text)}


def backlinks(pages, title):
    """The pages that link to a page."""
    return [page for page in pages.all() if key(title) in links(page.text)]
