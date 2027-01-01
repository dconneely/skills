"""Copy a feed into a store."""


def sync(client, store):
    cursor = None
    while True:
        page = client.page(cursor)
        for entry in page["entries"]:
            store.add(entry)
        cursor = page["next"]
        if cursor is None:
            return
