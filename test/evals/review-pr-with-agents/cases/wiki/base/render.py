"""Turn a page into HTML."""

from html import escape
from urllib.parse import quote

from links import LINK


def render(pages, text):
    def link(match):
        # The text is already escaped
        target = match[1].strip()
        style = "" if pages.get(target) else ' class="missing"'
        return f'<a href="/{quote(target)}"{style}>{match[2] or target}</a>'

    paragraphs = escape(text, quote=False).split("\n\n")
    return "\n".join(f"<p>{LINK.sub(link, paragraph.strip())}</p>" for paragraph in paragraphs)
