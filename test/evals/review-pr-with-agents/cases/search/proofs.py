"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys

from index import Index
from views import results_page

INDEX = Index()
INDEX.add("a", "tide")
INDEX.add("b", "tide", lang="cy")
INDEX.add("c", "tide")


def C1():
    INDEX.find("tide")
    assert INDEX.find("tide", lang="cy") == ["b"]


def C2():
    assert results_page(INDEX, "tide") == results_page(INDEX, "tide")


def C3():
    INDEX.find("tide")
    INDEX.remove("a")
    assert "a" not in INDEX.find("tide")

if __name__ == "__main__":
    globals()[sys.argv[1]]()
