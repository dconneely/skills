"""The shared files."""

from pathlib import Path

from access import can_write


class Files:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def path(self, name):
        if "/" in name or "\\" in name or name == "..":
            raise ValueError("a name has no folder")
        return self.root / name

    def read(self, user, name):
        return self.path(name).read_text(encoding="utf-8")

    def write(self, user, name, text):
        if not can_write(user):
            raise PermissionError(f"{user.name} may not write")
        self.path(name).write_text(text, encoding="utf-8")
