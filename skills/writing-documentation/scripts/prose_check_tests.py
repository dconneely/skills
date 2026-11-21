#!/usr/bin/env python3
"""Regression tests for prose_check.py.

Named *_tests.py, not test_*.py, which pytest and unittest discovery would
collect when run over any directory that contains the skill.
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from prose_check import check_text, main


def rules(text, **kwargs):
    return [finding.rule for finding in check_text(text, **kwargs)]


class PhraseTest(unittest.TestCase):
    def test_each_family_has_a_hit(self):
        cases = {
            "contrast": "It is not just a cache, but a queue.",
            "opener": "This section describes the installer.",
            "closer": "Retries hide outages. That is the real win.",
            "residue": "The flag is on. I hope this helps.",
            "hedge": "The change could potentially slow start-up.",
            "dash": "The cache " + chr(0x2014) + " when warm " + chr(0x2014) + " serves reads.",
            "plain-word": "We utilise the cache in order to save time.",
            "overused-word": "A robust and seamless installer.",
        }
        for rule, text in cases.items():
            with self.subTest(rule=rule):
                self.assertIn(rule, rules(text))

    def test_recap_transitions_and_vague_words(self):
        self.assertEqual(rules("Now that we have a cache, add a queue."), ["opener"])
        self.assertEqual(rules("With this in place, restart."), ["opener"])
        self.assertEqual(rules("Moreover, it is significantly faster."), ["plain-word"] * 2)

    def test_plain_prose_is_clean(self):
        text = (
            "The installer links each file into the home directory.\n"
            "It backs up an existing file first, so a second run changes nothing.\n"
        )
        self.assertEqual(check_text(text), [])

    def test_phrase_split_across_wrapped_lines(self):
        text = "The cache is not only fast but\nalso small.\n"
        self.assertEqual(rules(text), ["contrast"])

    def test_line_number_follows_the_match(self):
        text = "First line of prose.\nSecond line, which we utilise.\n"
        self.assertEqual([finding.line for finding in check_text(text)], [2])


class SkippedTextTest(unittest.TestCase):
    def test_code_quotes_links_and_front_matter_are_skipped(self):
        text = (
            "---\n"
            "description: a robust tool\n"
            "---\n\n"
            "Run `leverage --robust` and read [the guide](https://example.com/robust).\n\n"
            '"Robust" is a word the checker lists.\n\n'
            "> It is not just a tool, but a robust one.\n\n"
            "```text\n"
            "seamless output -- dashes and all\n"
            "```\n\n"
            "    indented robust code\n"
        )
        self.assertEqual(check_text(text), [])

    def test_curly_quotations_are_skipped(self):
        self.assertEqual(check_text(chr(0x201C) + "A robust tool" + chr(0x201D) + " he said.\n"), [])

    def test_wrapped_links_quotes_and_reference_definitions_are_skipped(self):
        text = (
            "Read [the\nguide](references/robust-guide.md) and [the ref][REF].\n\n"
            'She wrote "a very\nrobust system" in the note.\n\n'
            "| Command | Use |\n"
            "| --- | --- |\n"
            "| `tool [-a\\|-b --robust]` | Run the tool. |\n\n"
            "[REF]: docs/robust-guide.md\n"
            "[WRAPPED]:\n"
            "  docs/seamless-guide.md\n"
        )
        self.assertEqual(check_text(text), [])

    def test_unterminated_fence_is_an_error(self):
        with self.assertRaises(ValueError):
            check_text("```\ncode\n")


class AbbreviationTest(unittest.TestCase):
    def test_unexpanded_first_use_is_flagged_once(self):
        text = "Write an ADR for the change. The ADR records the reason.\n"
        findings = check_text(text)
        self.assertEqual([(f.rule, f.text) for f in findings], [("abbreviation", "ADR")])

    def test_expansion_before_or_after_is_accepted(self):
        for text in (
            "Write an architecture decision record (ADR). The ADR records it.\n",
            "Write an ADR (architecture decision record). The ADR records it.\n",
        ):
            with self.subTest(text=text):
                self.assertEqual(check_text(text), [])

    def test_known_and_plural_forms(self):
        self.assertEqual(check_text("Call the APIs over HTTPS.\n"), [])
        self.assertEqual(check_text("Run the STE check.\n", known={"STE"}), [])

    def test_headings_and_single_capitals_are_ignored(self):
        self.assertEqual(check_text("# ADR-0008\n\nVersion V2 is current.\n"), [])


class BoldLabelTest(unittest.TestCase):
    def test_three_bold_labelled_items_are_flagged_once(self):
        text = "- **One:** a\n- **Two:** b\n- **Three:** c\n- **Four:** d\n"
        self.assertEqual(rules(text), ["bold-labels"])

    def test_mixed_list_is_not_flagged(self):
        text = "- **One:** a\n- two\n- **Three:** c\n"
        self.assertEqual(rules(text), [])

    def test_code_fence_resets_bold_run(self):
        text = "- **One:** a\n- **Two:** b\n\n```text\nx\n```\n\n- **Three:** c\n"
        self.assertEqual(rules(text), [])


class LinkTest(unittest.TestCase):
    def test_relative_links_resolve_against_base(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            Path(base, "guide.md").write_text("x\n", encoding="utf-8")
            Path(base, "docs").mkdir()
            text = (
                "Read [the guide](guide.md#setup), [the docs](docs/) and [an\n"
                "old page](old.md). See [a site](https://example.com/x.md),\n"
                "[a section](#usage), ![a picture](missing%20image.png) and `[x](gone.md)`.\n\n"
                "[ref]: removed.md\n"
                "[wrapped]:\n"
                "  also-removed.md\n"
                "[ok]:\n"
                "  guide.md\n"
            )
            findings = check_text(text, base=base)
            self.assertEqual(
                [(f.rule, f.line, f.text) for f in findings],
                [
                    ("broken-link", 2, "old.md"),
                    ("broken-link", 3, "missing%20image.png"),
                    ("broken-link", 5, "removed.md"),
                    ("broken-link", 7, "also-removed.md"),
                ],
            )

    def test_links_are_not_checked_without_a_base(self):
        self.assertEqual(check_text("See [the page](old.md).\n"), [])


class CommandLineTest(unittest.TestCase):
    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_exit_codes_and_json(self):
        with tempfile.TemporaryDirectory() as directory:
            clean = Path(directory, "clean.md")
            clean.write_text("The installer links each file.\n", encoding="utf-8")
            dirty = Path(directory, "dirty.md")
            dirty.write_text("We leverage the cache.\n", encoding="utf-8")
            self.assertEqual(self.run_main([str(clean)])[0], 0)
            code, out, _ = self.run_main(["--format", "json", str(dirty)])
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(out)["findings"][0]["rule"], "plain-word")
            code, _, err = self.run_main([str(Path(directory, "missing.md"))])
            self.assertEqual(code, 2)
            self.assertIn("missing.md", err)


if __name__ == "__main__":
    unittest.main()
