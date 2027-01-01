"""Read pages of a feed."""

import time

DEFAULT_RETRIES = 3


class FeedError(Exception):
    """The service did not return a page."""


class Client:
    def __init__(self, send, retries=None, sleep=time.sleep):
        self.send = send
        self.retries = retries or DEFAULT_RETRIES
        self.sleep = sleep

    def page(self, cursor):
        for attempt in range(self.retries + 1):
            status, page = self.send(cursor)
            if status == 200:
                return page
            if attempt < self.retries:
                self.sleep(2 ** attempt)
        raise FeedError(f"status {status}")
