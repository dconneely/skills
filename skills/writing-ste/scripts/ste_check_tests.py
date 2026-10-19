#!/usr/bin/env python3
"""Focused regression tests for the local structural checker.

Named *_tests.py, not test_*.py, which pytest and unittest discovery would
collect when run over any directory that contains the skill.
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from ste_check import check_text, main, word_count

INSTRUCTION = (
    "Before you restore the database, record the backup identifier and the time of the last "
    "successful erasure replay in the separate recovery journal."
)


class StructuralCheckTest(unittest.TestCase):
    def test_separate_sentence_budgets(self):
        sentence = " ".join(["word"] * 23) + "."
        self.assertEqual(len(check_text(sentence, "procedural")), 1)
        self.assertEqual(check_text(sentence, "descriptive"), [])
        for mode, limit in (("procedural", 20), ("descriptive", 25)):
            with self.subTest(mode=mode):
                self.assertEqual(check_text(" ".join(["word"] * limit) + ".", mode), [])
                self.assertEqual(
                    len(check_text(" ".join(["word"] * (limit + 1)) + ".", mode)), 1
                )

    def test_original_restore_instruction_exceeds_procedural_budget(self):
        findings = check_text(INSTRUCTION, "procedural")
        self.assertEqual([finding.rule for finding in findings], ["sentence-length"])
        split = (
            "Before you restore the database, record the backup identifier in the separate "
            "recovery journal.\n\nBefore restoration, record the time of the last successful "
            "erasure replay in the same journal."
        )
        self.assertEqual(check_text(split, "procedural"), [])

    def test_mode_markers_are_explicit_and_block_scoped(self):
        sentence = " ".join(["word"] * 23) + "."
        text = (
            f"{sentence}\n\n<!-- ste: procedural -->\n{sentence}\n\n"
            f"<!-- ste: descriptive -->\n{sentence}"
        )
        findings = check_text(text, "descriptive")
        self.assertEqual([(f.line, f.mode) for f in findings], [(4, "procedural")])

    def test_markdown_fences_do_not_change_modes(self):
        text = (
            "````python\n```\n<!-- ste: procedural -->\ncode; code\n````\n"
            "~~~\nmore; code\n~~~\n" + " ".join(["word"] * 23) + "."
        )
        self.assertEqual(check_text(text, "descriptive"), [])

    def test_inline_literals_links_and_identifiers(self):
        text = (
            'Use `f(a; b)` and "a; b" with [the guide](https://example.org/a;b).\n'
            "Use `FORCE_VERSION_INCREMENT`."
        )
        self.assertEqual(check_text(text, "procedural"), [])

    def test_wrapped_sentences_report_original_start_line(self):
        text = "# Procedure\n\n" + " ".join(["word"] * 12) + "\n"
        text += " ".join(["word"] * 11) + "."
        findings = check_text(text, "procedural", "document.md")
        self.assertEqual([(f.file, f.line) for f in findings], [("document.md", 3)])

    def test_frontmatter_comments_headings_and_indented_code(self):
        text = (
            "---\ndescription: text; text\n---\n# Heading; not prose\n"
            "<!-- comment;\nstill comment; -->\n    literal; code\nStart the service."
        )
        self.assertEqual(check_text(text, "procedural"), [])

    def test_table_delimiters_and_cells(self):
        text = (
            "| Action | Result |\n| --- | --- |\n| Start the service. | Read the log. |"
        )
        self.assertEqual(check_text(text, "procedural"), [])

    def test_semicolons_are_findings_without_rewriting(self):
        source = "Spin up the service; read the log."
        self.assertEqual(
            [f.rule for f in check_text(source, "procedural")], ["semicolon"]
        )
        self.assertEqual(
            check_text("Start the service.\nRead the log.", "procedural"), []
        )

    def test_numbers_units_hyphenated_terms_and_lists(self):
        text = (
            "1. Record 3.4 ms.\n2. Record 1.9-2.0 ms.\n"
            "3. Read the audit-erasure journal."
        )
        self.assertEqual(check_text(text, "procedural"), [])
        self.assertEqual(word_count("Read 2 files."), 3)
        self.assertEqual(word_count("Record 3.4 ms."), 2)

    def test_distinct_operations_and_modality_are_not_normalised(self):
        text = (
            "Delete the live entity. Erase personal values from its audit history. "
            "Remove the file from the export directory.\n\n"
            "The query may have returned erased data. "
            "The team should investigate before releasing the report."
        )
        self.assertEqual(check_text(text, "descriptive"), [])

    def test_unterminated_markdown_is_not_a_clean_result(self):
        for text in ("---\nkey: value", "```\ncode", "<!-- comment"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_text(text, "descriptive")

    def test_cli_json_and_source_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.txt"
            path.write_text("Start the service; read the log.", encoding="utf-8")
            before = path.read_bytes()
            output = io.StringIO()
            with redirect_stdout(output):
                status = main(["--mode", "procedural", "--format", "json", str(path)])
            self.assertEqual(status, 1)
            self.assertEqual(
                json.loads(output.getvalue())["findings"][0]["rule"], "semicolon"
            )
            self.assertEqual(path.read_bytes(), before)
            path.write_text("Start the service.", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--mode", "procedural", str(path)]), 0)

    def test_input_errors_have_error_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.txt"
            invalid = Path(directory) / "invalid.txt"
            invalid.write_bytes(b"\xff")
            malformed = Path(directory) / "malformed.txt"
            malformed.write_text("```\ncode", encoding="utf-8")
            for path in (missing, invalid, malformed):
                with self.subTest(path=path), redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(main(["--mode", "descriptive", str(path)]), 2)
                    self.assertIn(str(path), errors.getvalue())


if __name__ == "__main__":
    unittest.main()
