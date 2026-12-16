"""Per-user upload storage under a configurable data root."""

import re
from pathlib import Path

ALLOWED_EXTENSIONS = (".txt", ".md", ".csv")

_SAFE_ID = re.compile(r"^[a-z0-9-]{1,64}$")


class Storage:
    def __init__(self, root, max_bytes=1024 * 1024):
        self.root = Path(root)
        self.max_bytes = max_bytes
        self.root.mkdir(parents=True, exist_ok=True)

    def user_dir(self, user_id):
        directory = self.root / user_id
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def list(self, user_id):
        directory = self.user_dir(user_id)
        return sorted(p for p in directory.iterdir() if p.is_file())

    def save(self, user_id, doc_id, data, original_name=""):
        if not _SAFE_ID.match(user_id) or not _SAFE_ID.match(doc_id):
            raise ValueError("invalid identifier")
        if len(data) > self.max_bytes:
            raise ValueError("upload exceeds size limit")
        extension = Path(original_name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise ValueError("unsupported file type")
        path = self.user_dir(user_id) / (doc_id + extension)
        path.write_bytes(data)
        return path

    def delete(self, user_id, doc_id):
        directory = self.user_dir(user_id)
        for candidate in directory.glob(doc_id + ".*"):
            candidate.unlink()
