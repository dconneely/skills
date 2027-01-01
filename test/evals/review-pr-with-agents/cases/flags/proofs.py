"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys

from client import Client
from preview import reach
from store import Flag, Store

USERS = [f"user{n}" for n in range(1000)]


def J1():
    store = Store()
    store.save(Flag("dark", "web", percent=100))
    assert all(Client(store).enabled("dark", user) for user in USERS)


def J2():
    store = Store()
    client = Client(store)
    store.save_segment("staff", {"ada"})
    store.save(Flag("dark", "web", segments={"staff"}))
    client.enabled("dark", "ada")
    store.save_segment("staff", set())
    assert not client.enabled("dark", "ada")


def J3():
    store = Store()
    store.save_segment("staff", {"ada"})
    store.save(Flag("dark", "web", segments={"staff"}))
    reach(store, "dark", ["ada"], without={"staff"})
    assert store.flag("dark").segments == {"staff"}


if __name__ == "__main__":
    globals()[sys.argv[1]]()
