"""Who may read a page."""


def can_read(page, reader, members):
    return not page.private or reader in members
