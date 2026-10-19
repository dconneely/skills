#!/usr/bin/env python3
"""Regression tests for the threat model validator.

Named *_tests.py, not test_*.py, which pytest and unittest discovery would
collect when run over any directory that contains the skill.
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from check_threat_model import check_text, main, path_outside_repo

VALID = """\
# Threat Model: Orders API

- **Mode:** full
- **Revision modelled:** 0123abc
- **Date:** 2026-01-01
- **ASVS level:** L2, confirmed by the owner
- **Changes since the previous version:** First version

## Summary

Cross-tenant reads are the main risk. First actions: ACT-001, ACT-002.

## Scope and Assumptions

- **In scope:** `src/orders/`

## Coverage

| Area   | Status   | Reason |
| ------ | -------- | ------ |
| `src/` | modelled | -      |

## System Model

| Component | Runs as | Evidence                         |
| --------- | ------- | -------------------------------- |
| Orders API | server | `src/orders/OrderController.java` |

## Assets and Actors

| Asset  | Why it matters | Objective |
| ------ | -------------- | --------- |
| Orders | Customer data  | C, I      |

## Threats

| ID     | Element    | STRIDE | OWASP, CWE              | Abuse path      | Likelihood | Impact | Priority          | Treatment |
| ------ | ---------- | ------ | ----------------------- | --------------- | ---------- | ------ | ----------------- | --------- |
| TM-001 | Orders API | E      | A01:2025, CWE-639       | Read by ID      | high       | high   | critical -> medium | Mitigate  |
| TM-002 | Orders API | D      | API4:2023, CWE-770      | Flood exports   | medium     | low    | low               | Accept    |

### Attack Trees

```text
Goal: read another tenant's orders                [TM-001]
  OR  Request an order by ID
        blocked by C-001, C-002
```

## Controls

| ID    | Control              | Threats | Layer       | Function | Status   | Evidence                          | ASVS 5.0 | Verification |
| ----- | -------------------- | ------- | ----------- | -------- | -------- | --------------------------------- | -------- | ------------ |
| C-001 | Owner check in query | TM-001  | data        | prevent  | proposed |                                   | V8.2.2   | Two-user test |
| C-002 | Alert on bulk reads  | TM-001  | process     | detect   | existing | `src/orders/OrderController.java` | V16.3.1  | Alert test   |

## Single Points of Failure

None: every high or critical threat has two independent controls.

## Residual Risk

| Threat | Treatment | Reason        | Owner | Review by  |
| ------ | --------- | ------------- | ----- | ---------- |
| TM-002 | Accept    | Low, rate-limited upstream | Ops | 2026-06-01 |

## Action Plan

| ID      | Action                     | Closes        | Where                  | Done when            | Effort | Risk           | Depends on | Status |
| ------- | -------------------------- | ------------- | ---------------------- | -------------------- | ------ | -------------- | ---------- | ------ |
| ACT-001 | Filter order reads by owner | TM-001, C-001 | `src/orders/`          | Two-user test passes | small  | Admin reports  | -          | Open   |
| ACT-002 | Confirm the bulk-read alert | C-002         | Monitoring             | Alert fires in test  | small  | None           | -          | Open   |

## Challenge Log

| Claim checked | How | Result |
| ------------- | --- | ------ |
| C-002 exists  | Read the code | Confirmed |
"""


def rules(text, repo=None):
    return [finding.rule for finding in check_text(text, repo)]


class ValidatorTest(unittest.TestCase):
    def test_valid_document_passes(self):
        self.assertEqual(rules(VALID), [])

    def test_evidence_paths_checked_against_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.assertIn("evidence-path", rules(VALID, repo))
            (repo / "src" / "orders").mkdir(parents=True)
            (repo / "src" / "orders" / "OrderController.java").write_text("", encoding="utf-8")
            self.assertEqual(rules(VALID, repo), [])

    def test_evidence_paths_must_stay_in_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / "src" / "orders").mkdir(parents=True)
            (repo / "src" / "orders" / "OrderController.java").write_text("", encoding="utf-8")
            outside = Path(tmp) / "outside.yml"
            outside.write_text("", encoding="utf-8")
            # An existing file outside the repository, named absolutely and by "..", fails.
            for path in (outside.as_posix(), "../outside.yml", "src/../../outside.yml"):
                with self.subTest(path=path):
                    text = VALID.replace("`src/orders/OrderController.java` |", f"`{path}` |", 1)
                    self.assertIn("evidence-path", rules(text, repo))
            # A ".." that stays inside the repository is fine.
            inside = VALID.replace(
                "`src/orders/OrderController.java` |",
                "`src/orders/../orders/OrderController.java` |",
                1,
            )
            self.assertEqual(rules(inside, repo), [])

    def test_evidence_paths_portable_and_specific(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "src" / "orders").mkdir(parents=True)
            (repo / "src" / "orders" / "OrderController.java").write_text("", encoding="utf-8")

            def evidence(path):
                text = VALID.replace("`src/orders/OrderController.java` |", f"`{path}` |", 1)
                return [f.message for f in check_text(text, repo) if f.rule == "evidence-path"]

            # Routes, media types and labels are not paths, in evidence or in prose.
            for token in ("/orders/{id}", "application/json", "pod-security.kubernetes.io/enforce"):
                with self.subTest(token=token):
                    self.assertEqual(evidence(token), [])
            prose = VALID.replace(
                "## Assets and Actors", "Serves `/orders/{id}` as `application/json`.\n\n## Assets and Actors"
            )
            self.assertEqual(rules(prose, repo), [])
            # Backslashes are accepted as separators, so a Windows-written path passes everywhere.
            self.assertEqual(evidence("src\\orders\\OrderController.java"), [])
            # Letter case must match, as it must on Linux.
            self.assertIn("differs in case", " ".join(evidence("src/Orders/OrderController.java")))
            self.assertIn("differs in case", " ".join(evidence("src/orders/ordercontroller.JAVA")))
            # An absolute path without an extension that exists here is still refused.
            with tempfile.TemporaryDirectory() as outside:
                self.assertIn("is absolute", " ".join(evidence(Path(outside).as_posix())))
            # Home-relative paths and patterns are named for what they are.
            self.assertIn("starts with ~", " ".join(evidence("~/app.yml")))
            self.assertIn("is a pattern", " ".join(evidence("src/**/*.java")))

    def test_case_mismatch_before_full_path_existence(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "src" / "orders").mkdir(parents=True)
            (repo / "src" / "orders" / "OrderController.java").write_text("", encoding="utf-8")
            # On a case-sensitive filesystem, the full misspelt file path is not a file.
            with patch("check_threat_model.os.path.isfile", return_value=False):
                for path in ("src/Orders/OrderController.java", "src/orders/ordercontroller.JAVA"):
                    with self.subTest(path=path):
                        self.assertIn("differs in case", path_outside_repo(repo, path))

    def test_missing_or_non_directory_path_components(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "src").mkdir()
            (repo / "src" / "file.java").write_text("", encoding="utf-8")
            for path in ("src/missing.java", "src/missing/file.java", "src/file.java/child.java"):
                with self.subTest(path=path):
                    self.assertIn("does not exist", path_outside_repo(repo, path))
            self.assertEqual(path_outside_repo(repo, "src/file.java"), "")
            self.assertEqual(path_outside_repo(repo, "src"), "")

    def test_unreadable_inputs_are_usage_errors(self):
        import check_threat_model as validator

        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "report.md"
            binary.write_bytes(b"\xff\xfe not UTF-8")
            with redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(binary)]), 2)
            good = Path(tmp) / "good.md"
            good.write_text(VALID, encoding="utf-8")
            saved = validator.CWE_IDS
            validator.CWE_IDS = Path(tmp) / "missing.txt"
            try:
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(main([str(good)]), 2)
            finally:
                validator.CWE_IDS = saved

    def test_mode_and_sections(self):
        self.assertIn("mode", rules(VALID.replace("**Mode:** full", "**Mode:** ")))
        self.assertIn("section", rules(VALID.replace("## Coverage", "## Scope notes")))
        focused = VALID.replace("**Mode:** full", "**Mode:** focused").replace(
            "## Coverage", "## Notes"
        )
        self.assertNotIn("section", rules(focused))

    def test_two_control_rule(self):
        one_control = VALID.replace(
            "| C-002 | Alert on bulk reads  | TM-001  |", "| C-002 | Alert on bulk reads  | -       |"
        )
        self.assertIn("two-control-rule", rules(one_control))
        listed = one_control.replace(
            "None: every high or critical threat has two independent controls.",
            "TM-001 rests on C-001 alone.",
        )
        self.assertNotIn("two-control-rule", rules(listed))

    def test_two_controls_need_a_preventive_one(self):
        no_prevent = VALID.replace("| data        | prevent  |", "| data        | detect   |")
        self.assertIn("two-control-rule", rules(no_prevent))

    def test_critical_threat_needs_attack_tree(self):
        self.assertIn("attack-tree", rules(VALID.replace("[TM-001]", "")))

    def test_priority_before_controls_is_used(self):
        lowered = VALID.replace("critical -> medium", "medium").replace("[TM-001]", "")
        self.assertNotIn("attack-tree", rules(lowered))

    def test_accepted_high_threat_needs_residual_risk(self):
        text = VALID.replace("| low               | Accept    |", "| high              | Accept    |")
        self.assertNotIn("residual-risk", rules(text))
        text = text.replace("| TM-002 | Accept    | Low, rate-limited", "| -      | Accept    | Low, rate-limited")
        self.assertIn("residual-risk", rules(text))

    def test_ids_unique_and_defined(self):
        self.assertIn("undefined-id", rules(VALID + "\nSee TM-009.\n"))
        duplicate = VALID.replace("| ACT-002 |", "| ACT-001 |").replace("ACT-001, ACT-002", "ACT-001")
        self.assertIn("duplicate-id", rules(duplicate))

    def test_actions(self):
        self.assertIn("action", rules(VALID.replace("| small  | Admin reports  |", "| tiny   | Admin reports  |")))
        self.assertIn("action", rules(VALID.replace("Two-user test passes", "")))
        self.assertIn("action", rules(VALID.replace("| TM-001, C-001 |", "| TM-001        |")))
        self.assertIn("first-actions", rules(VALID.replace("First actions: ACT-001, ACT-002.", "")))

    def test_existing_control_needs_evidence(self):
        text = VALID.replace("| existing | `src/orders/OrderController.java` |", "| existing |  |")
        self.assertIn("evidence", rules(text))

    def test_standards_identifiers(self):
        self.assertIn("asvs", rules(VALID.replace("V8.2.2", "V8.2.99")))
        self.assertIn("owasp", rules(VALID.replace("A01:2025", "A01:2021")))
        self.assertIn("owasp", rules(VALID.replace("API4:2023", "API11:2023")))
        self.assertIn("owasp", rules(VALID + "\nLLM01 applies.\n"))
        self.assertNotIn("owasp", rules(VALID + "\nLLM01:2025 and ASI02 apply.\n"))

    def test_cwe_identifiers(self):
        self.assertNotIn("cwe", rules(VALID + "\nCWE-89 and CWE-863 apply.\n"))
        self.assertIn("cwe", rules(VALID + "\nCWE-99999 applies.\n"))  # not an entry
        self.assertIn("cwe", rules(VALID + "\nCWE-1003 applies.\n"))  # a view: prohibited
        self.assertIn("cwe", rules(VALID + "\nCWE-284 applies.\n"))  # a pillar: discouraged

    def test_placeholders_and_secrets(self):
        self.assertIn("placeholder", rules(VALID + "\n<!-- fill in -->\n"))
        # Built at run time so that no key-shaped literal is committed for Gitleaks to flag.
        fake_key = "AKIA" + "ABCDEFGHIJKLMNOP"
        self.assertIn("secret", rules(VALID + f"\nkey {fake_key}\n"))

    def test_template_fails(self):
        template = Path(__file__).resolve().parent.parent / "templates" / "threat-model.md"
        found = rules(template.read_text(encoding="utf-8"))
        self.assertIn("placeholder", found)
        self.assertIn("mode", found)

    def test_main_exit_codes_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.md"
            good.write_text(VALID, encoding="utf-8")
            bad = Path(tmp) / "bad.md"
            bad.write_text(VALID.replace("## Controls", "## Other"), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(good)]), 0)
                self.assertEqual(main([str(bad)]), 1)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main([str(bad), "--format", "json"]), 1)
            payload = json.loads(out.getvalue())
            # Without the controls section, C-001 and C-002 are undefined and TM-001 loses both.
            self.assertEqual(
                [f["rule"] for f in payload["findings"]],
                ["section", "undefined-id", "undefined-id", "two-control-rule"],
            )
            with redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(Path(tmp) / "missing.md")]), 2)


if __name__ == "__main__":
    unittest.main()
