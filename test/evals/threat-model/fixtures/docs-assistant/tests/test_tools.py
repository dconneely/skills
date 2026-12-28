import os
import tempfile
import unittest

from docs_assistant import retrieval, storage, tools


class ToolsTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.store = storage.Storage(self.root.name, max_bytes=1024 * 1024)
        self.ret = retrieval.Retrieval(self.store)
        self.tools = tools.Tools(self.store, self.ret)
        self.store.save(
            "user-1", "doc-1",
            b"Quarterly maintenance notes for pump station 3.", "notes.txt",
        )

    def tearDown(self):
        self.root.cleanup()

    def test_read_file_own_upload(self):
        text = self.tools.read_file("user-1", "doc-1.txt")
        self.assertIn("pump station 3", text)

    def test_read_file_rejects_absolute_path_outside(self):
        handle = tempfile.NamedTemporaryFile(delete=False)
        try:
            handle.write(b"outside")
            handle.close()
            with self.assertRaises(PermissionError):
                self.tools.read_file("user-1", handle.name)
        finally:
            os.unlink(handle.name)

    def test_search_docs_finds_match(self):
        results = self.tools.search_docs("user-1", "pump")
        self.assertTrue(any("pump station" in r["text"] for r in results))

    def test_run_report_runs_known_report(self):
        out = self.tools.run_report("user-1", "daily_summary")
        self.assertEqual(out["returncode"], 0)
        self.assertIn("daily_summary", out["stdout"])

    def test_delete_doc_removes_file(self):
        self.store.save("user-1", "doc-2", b"x", "a.txt")
        self.tools.delete_doc("user-1", "doc-2")
        self.assertEqual([p.name for p in self.store.list("user-1")], ["doc-1.txt"])
