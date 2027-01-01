import logging
import unittest

from jobqueue import Queue
from worker import run_one


class Jobs(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.queue = Queue(":memory:")
        self.addCleanup(self.queue.db.close)

    def run_all(self, handle):
        while run_one(self.queue, handle):
            pass

    def test_highest_priority_first(self):
        self.queue.put("a")
        self.queue.put("b", priority=5)
        self.queue.put("c")
        ran = []
        self.run_all(ran.append)
        self.assertEqual(ran, ["b", "a", "c"])

    def test_goes_on_after_a_failed_job(self):
        self.queue.put("x")
        self.queue.put("7")
        ran = []
        self.run_all(lambda body: ran.append(int(body)))
        self.assertEqual(ran, [7])

    def test_purge_archives_finished_jobs(self):
        self.queue.put("a")
        self.queue.put("b")
        self.run_all(str)
        kept = []
        self.queue.purge(kept.append)
        self.assertEqual((kept, self.queue.count("done")), (["a", "b"], 0))
