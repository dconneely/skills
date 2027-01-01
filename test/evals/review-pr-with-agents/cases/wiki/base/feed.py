"""The latest changes, for the front page and for feed readers."""


def feed(site, reader, number=10):
    """Lines for the latest changes, newest first."""
    latest = site.history.latest[::-1][:number]
    return [f"{change.title}, by {change.author}: {change.text[:60]}" for change in latest]
