import unittest

from jobqueue import Queue
from worker import run_one


class Jobs(unittest.TestCase):
    def setUp(self):
        self.queue = Queue(":memory:")
        self.addCleanup(self.queue.db.close)

    def test_runs_in_order(self):
        self.queue.put("a")
        self.queue.put("b")
        ran = []
        while run_one(self.queue, ran.append):
            pass
        self.assertEqual(ran, ["a", "b"])

    def test_purge(self):
        self.queue.put("a")
        run_one(self.queue, str)
        self.queue.purge()
        self.assertEqual(self.queue.count("done"), 0)
