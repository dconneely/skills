"""Copy a feed into a store."""


def sync(client, store):
    """Copy the pages that the store does not have yet."""
    while True:
        page = client.page(store.cursor)
        store.cursor = page["next"]
        for entry in page["entries"]:
            store.add(entry)
        if store.cursor is None:
            return
