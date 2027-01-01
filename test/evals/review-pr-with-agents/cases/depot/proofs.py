"""Show that each fault is real: each function fails on the change and passes once it is fixed."""

import sys
import tempfile
from pathlib import Path

from access import User
from files import Files
from trash import delete


def D1():
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "files").mkdir()
        try:
            Files(Path(folder) / "files", env={}).path("../files-old/x")
        except ValueError:
            return
    raise AssertionError("accepted")


def D2():
    with tempfile.TemporaryDirectory() as folder:
        files = Files(folder, env={})
        files.write(User("Ed", "editor"), "a.txt", "hello")
        try:
            delete(files, User("Vi", "viewer"), "a.txt")
        except PermissionError:
            return
    raise AssertionError("deleted")


def D3():
    assert not Files(".", env={"DEPOT_READ_ONLY": "0"}).read_only

if __name__ == "__main__":
    globals()[sys.argv[1]]()
