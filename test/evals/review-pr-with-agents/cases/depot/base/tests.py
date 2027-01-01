import tempfile
import unittest

from access import User
from files import Files
from trash import delete


class Depot(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.files = Files(folder.name)
        self.editor, self.guest = User("Ed", "editor"), User("Gail", "guest")

    def test_write_and_read(self):
        self.files.write(self.editor, "a.txt", "hello")
        self.assertEqual(self.files.read(self.guest, "a.txt"), "hello")

    def test_guest_cannot_delete(self):
        with self.assertRaises(PermissionError):
            delete(self.files, self.guest, "a.txt")
