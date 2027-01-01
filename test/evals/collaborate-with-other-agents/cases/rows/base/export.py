import store


def lines():
    """The rows as lines of text."""
    return [f"{name},{count}" for name, count in store.fetch_rows()]
