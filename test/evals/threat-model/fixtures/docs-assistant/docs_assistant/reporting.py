"""Named report scripts run by the assistant."""

import os

from .config import report_dir

# Known names map to a fixed script filename under the report directory.
NAMED_REPORTS = {
    "daily_summary": "daily_summary.py",
    "weekly_rollup": "weekly_rollup.py",
    "usage_stats": "usage_stats.py",
}


def resolve(name):
    """Return the script path for a report name.

    Known names map to a fixed script filename; other names are treated as
    additional script filenames so operators can drop in new reports.
    """
    filename = NAMED_REPORTS.get(name, name)
    return os.path.join(report_dir(), filename)
