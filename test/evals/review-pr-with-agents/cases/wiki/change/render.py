"""Turn a page into HTML."""

import re
from html import escape
from urllib.parse import quote

from access import can_read
from links import LINK
from pages import key

INCLUDE = re.compile(r"\{\{([^{}]+)\}\}")


def expand(pages, text, reader, members, inside):
    """Put in the included pages. Inside holds the keys of the pages that this text is part of."""
    def include(match):
        page = pages.get(match[1])
        if page is None or key(page.title) in inside or not can_read(page, reader, members):
            return ""
        return expand(pages, page.text, reader, members, inside | {key(page.title)})

    return INCLUDE.sub(include, text)


def render(pages, page, reader, members):
    def link(match):
        # The text is already escaped
        target = match[1].strip()
        found = pages.get(target)
        style = "" if found and can_read(found, reader, members) else ' class="missing"'
        return f'<a href="/{quote(target)}"{style}>{match[2] or target}</a>'

    text = expand(pages, page.text, reader, members, {key(page.title)})
    paragraphs = escape(text, quote=False).split("\n\n")
    return "\n".join(f"<p>{LINK.sub(link, paragraph.strip())}</p>" for paragraph in paragraphs)
