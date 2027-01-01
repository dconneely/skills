from store import fetch_rows


def newest():
    """The newest row, or None."""
    rows = fetch_rows()
    return rows[-1] if rows else None
