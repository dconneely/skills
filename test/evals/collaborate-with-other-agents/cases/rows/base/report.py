from store import fetch_rows


def total():
    """The sum over all rows."""
    return sum(count for _, count in fetch_rows())
