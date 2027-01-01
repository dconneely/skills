"""Find pages."""


def search(pages, words):
    """The titles of the pages that have all the words."""
    wanted = words.casefold().split()
    return [page.title for page in pages.all()
            if all(word in f"{page.title} {page.text}".casefold() for word in wanted)]
