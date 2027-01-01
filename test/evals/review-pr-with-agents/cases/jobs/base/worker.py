"""Run jobs from the queue."""


def run_one(queue, handle):
    """Run the next job. Return whether there was one."""
    job = queue.take()
    if job is None:
        return False
    handle(job[1])
    queue.mark(job[0], "done")
    return True
