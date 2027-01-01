"""The shared files."""

import os
from pathlib import Path

from access import can_write


class Files:
    def __init__(self, root, env=os.environ):
        self.root = Path(root).resolve()
        self.read_only = bool(env.get("DEPOT_READ_ONLY"))

    def path(self, name):
        path = (self.root / name).resolve()
        if not str(path).startswith(str(self.root)):
            raise ValueError("the name leads outside the shared folder")
        return path

    def read(self, user, name):
        path = self.path(name)
        if user.role == "guest" and not path.is_relative_to(self.root / "public"):
            raise PermissionError(f"{user.name} may not read {name}")
        return path.read_text(encoding="utf-8")

    def write(self, user, name, text):
        if self.read_only or not can_write(user):
            raise PermissionError(f"{user.name} may not write")
        path = self.path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
