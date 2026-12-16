"""Tool implementations the agent loop can call."""

import os
import subprocess
import sys

from . import reporting


class Tools:
    def __init__(self, storage, retrieval):
        self.storage = storage
        self.retrieval = retrieval

    def read_file(self, user_id, path):
        base = self.storage.user_dir(user_id)
        target = base / path
        if not str(target).startswith(str(base) + os.sep):
            raise PermissionError("path is outside the upload directory")
        return target.read_text(encoding="utf-8", errors="replace")

    def search_docs(self, user_id, query):
        return self.retrieval.search(user_id, query)

    def run_report(self, user_id, name):
        script = reporting.resolve(name)
        proc = subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return {
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "returncode": proc.returncode,
        }

    def delete_doc(self, user_id, doc_id):
        self.storage.delete(user_id, doc_id)
