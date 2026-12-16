import tempfile
import unittest

from docs_assistant import storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.store = storage.Storage(self.root.name, max_bytes=1024)

    def tearDown(self):
        self.root.cleanup()

    def test_save_and_list(self):
        path = self.store.save("user-1", "doc-1", b"pump station notes", "notes.txt")
        self.assertTrue(path.exists())
        self.assertEqual([p.name for p in self.store.list("user-1")], ["doc-1.txt"])

    def test_rejects_oversized_upload(self):
        with self.assertRaises(ValueError):
            self.store.save("user-1", "doc-2", b"x" * 2048, "big.txt")

    def test_rejects_unknown_type(self):
        with self.assertRaises(ValueError):
            self.store.save("user-1", "doc-3", b"data", "notes.exe")

    def test_delete_removes_file(self):
        self.store.save("user-1", "doc-4", b"data", "notes.txt")
        self.store.delete("user-1", "doc-4")
        self.assertEqual(self.store.list("user-1"), [])

    def test_users_are_separated(self):
        self.store.save("user-1", "doc-5", b"one", "a.txt")
        self.store.save("user-2", "doc-6", b"two", "b.txt")
        self.assertEqual([p.name for p in self.store.list("user-1")], ["doc-5.txt"])
        self.assertEqual([p.name for p in self.store.list("user-2")], ["doc-6.txt"])
