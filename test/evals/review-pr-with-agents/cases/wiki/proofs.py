"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys

from wiki import Site


def L1():
    site = Site(["ada"])
    site.edit("Alarm", "The code is 1111.", "ada", private=True)
    assert not site.front(None) and len(site.front("ada")) == 1


def L2():
    site = Site(["ada"])
    site.edit("Fees", "None", "ada")
    site.rename("Fees", "Costs", "ada")
    assert len(site.history.of("Costs")) == 1


def L3():
    site = Site(["ada"])
    site.edit("Fees", "None", "ada")
    site.edit("Home", "See [[fees]] or [[Fees|what it costs]].", "ada")
    site.rename("Fees", "Costs", "ada")
    assert "missing" not in site.view("Home", None)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
