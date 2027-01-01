"""Read pages of a feed."""


class FeedError(Exception):
    """The service did not return a page."""


class Client:
    def __init__(self, send):
        self.send = send

    def page(self, cursor):
        status, page = self.send(cursor)
        if status != 200:
            raise FeedError(f"status {status}")
        return page
