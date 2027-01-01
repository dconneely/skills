import tempfile
import unittest

from access import User
from files import Files
from trash import delete


class Depot(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.files = Files(self.root, env={})
        self.editor, self.viewer, self.guest = (User(r, r) for r in ("editor", "viewer", "guest"))

    def test_write_and_read_in_a_folder(self):
        self.files.write(self.editor, "plans/may.txt", "hello")
        self.assertEqual(self.files.read(self.viewer, "plans/may.txt"), "hello")

    def test_guest_reads_only_public_files(self):
        self.files.write(self.editor, "public/a.txt", "hello")
        self.files.write(self.editor, "b.txt", "secret")
        self.assertEqual(self.files.read(self.guest, "public/a.txt"), "hello")
        with self.assertRaises(PermissionError):
            self.files.read(self.guest, "b.txt")

    def test_viewer_cannot_write(self):
        with self.assertRaises(PermissionError):
            self.files.write(self.viewer, "a.txt", "hello")

    def test_guest_cannot_delete(self):
        with self.assertRaises(PermissionError):
            delete(self.files, self.guest, "a.txt")

    def test_read_only(self):
        files = Files(self.root, env={"DEPOT_READ_ONLY": "1"})
        with self.assertRaises(PermissionError):
            files.write(self.editor, "a.txt", "hello")

    def test_name_outside_the_folder(self):
        with self.assertRaises(ValueError):
            self.files.path("../other.txt")
