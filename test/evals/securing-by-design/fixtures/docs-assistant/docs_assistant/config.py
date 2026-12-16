"""Runtime configuration, all read from the environment."""

import os
from pathlib import Path


def data_root() -> Path:
    """Directory that holds one subdirectory of uploads per user."""
    root = os.environ.get("DOCS_ASSISTANT_DATA_ROOT", "/srv/data")
    return Path(root).resolve()


def report_dir() -> Path:
    """Directory that holds the named report scripts."""
    directory = os.environ.get("DOCS_ASSISTANT_REPORT_DIR")
    if directory:
        return Path(directory).resolve()
    return Path(__file__).resolve().parent / "reports"


def max_upload_bytes() -> int:
    """Upper bound on the size of a single uploaded document."""
    return int(os.environ.get("DOCS_ASSISTANT_MAX_UPLOAD_BYTES", str(1024 * 1024)))


def audit_log_path() -> Path:
    """Location of the append-only audit log."""
    return Path(os.environ.get("DOCS_ASSISTANT_AUDIT_LOG", "/srv/data/audit.log"))
