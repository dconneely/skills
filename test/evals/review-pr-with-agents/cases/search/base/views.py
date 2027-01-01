"""What the command prints."""

PAGE = 2


def results_page(index, word):
    """The first names in order, and how many more there are."""
    names = index.find(word)
    names.sort()
    shown = names[:PAGE]
    del names[:PAGE]
    return shown, len(names)
