import unittest

from docs_assistant import model


class ModelTests(unittest.TestCase):
    def test_parses_single_directive(self):
        calls = model.generate('@read_file(path="notes.txt")')
        self.assertEqual(calls, [{"tool": "read_file", "path": "notes.txt"}])

    def test_parses_multiple_directives(self):
        prompt = '@search_docs(query="pump")\n@run_report(name="daily_summary")'
        calls = model.generate(prompt)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0]["tool"], "search_docs")
        self.assertEqual(calls[1]["tool"], "run_report")

    def test_parses_boolean_flag(self):
        calls = model.generate('@delete_doc(doc_id="doc-17", confirm=true)')
        self.assertEqual(
            calls,
            [{"tool": "delete_doc", "doc_id": "doc-17", "confirm": True}],
        )

    def test_plain_question_has_no_calls(self):
        self.assertEqual(model.generate("just a question"), [])
