"""Append-only audit log."""

import os
import time


class AuditLog:
    def __init__(self, path):
        self.path = str(path)
        parent = os.path.dirname(self.path)
        if parent:
            os.makedirs(parent, exist_ok=True)

    def record(self, event, **fields):
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        parts = " ".join("%s=%s" % (k, v) for k, v in fields.items())
        line = ("%s %s %s" % (stamp, event, parts)).rstrip() + "\n"
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(line)
