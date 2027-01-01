"""Read rows from the store."""

ROWS = [("ada", 3), ("ben", 5)]


def fetch_rows(limit=None):
    """The rows, oldest first."""
    return ROWS[:limit]
