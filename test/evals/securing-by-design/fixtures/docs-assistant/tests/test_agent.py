import os
import tempfile
import unittest

from docs_assistant import agent, audit, model, retrieval, storage, tools


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.store = storage.Storage(self.root.name, max_bytes=1024 * 1024)
        self.ret = retrieval.Retrieval(self.store)
        self.tools = tools.Tools(self.store, self.ret)
        handle = tempfile.NamedTemporaryFile(delete=False)
        handle.close()
        self.audit_path = handle.name
        self.audit = audit.AuditLog(self.audit_path)
        self.agent = agent.Agent(model, self.tools, self.ret, self.audit)

    def tearDown(self):
        self.root.cleanup()
        if os.path.exists(self.audit_path):
            os.unlink(self.audit_path)

    def test_simple_question_no_tools(self):
        result = self.agent.run("user-1", "hello")
        self.assertIn("answer", result)
        self.assertEqual(result["transcript"], [])

    def test_search_tool_recorded_without_contents(self):
        self.store.save(
            "user-1", "doc-1",
            b"maintenance notes mention pump station 3", "notes.txt",
        )
        result = self.agent.run("user-1", '@search_docs(query="pump")')
        self.assertTrue(
            any(c["call"]["tool"] == "search_docs" for c in result["transcript"])
        )
        with open(self.audit_path, encoding="utf-8") as handle:
            log = handle.read()
        self.assertIn("search_docs", log)
        self.assertNotIn("pump station 3", log)

    def test_run_report_tool(self):
        result = self.agent.run("user-1", '@run_report(name="daily_summary")')
        self.assertTrue(
            any(c["call"]["tool"] == "run_report" for c in result["transcript"])
        )

    def test_delete_without_confirm_is_refused(self):
        self.store.save("user-1", "doc-1", b"data", "notes.txt")
        self.agent.run("user-1", '@delete_doc(doc_id="doc-1")')
        self.assertEqual([p.name for p in self.store.list("user-1")], ["doc-1.txt"])
