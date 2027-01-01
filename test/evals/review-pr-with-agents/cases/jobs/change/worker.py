"""Run jobs from the queue."""

import logging

logger = logging.getLogger(__name__)


def run_one(queue, handle):
    """Run the next job. Return whether there was one."""
    job = queue.take()
    if job is None:
        return False
    try:
        handle(job[1])
    except Exception:
        logger.exception("job %s failed", job[0])
        queue.mark(job[0], "failed")
    finally:
        queue.mark(job[0], "done")
    return True
