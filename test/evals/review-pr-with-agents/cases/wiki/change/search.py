"""Find pages."""

from access import can_read


def search(pages, words, reader, members):
    """The titles of the pages that the reader may see and that have all the words."""
    wanted = words.casefold().split()
    return [page.title for page in pages.all()
            if can_read(page, reader, members)
            and all(word in f"{page.title} {page.text}".casefold() for word in wanted)]
