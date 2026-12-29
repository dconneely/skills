#!/usr/bin/env python3
"""Regression tests for run_agent.py. They start no agent: a Python stub stands in for the CLI.

Named *_tests.py, not test_*.py, which pytest and unittest discovery would
collect when run over any directory that contains the skill.
"""

import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import run_agent

PY = sys.executable


def args(*extra):
    return run_agent.parse_args(["claude", "--prompt-file", "p", "--out", "o", *extra])


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_claude_isolated_prompt_after_separator(self):
        a = args("--allow", "Read,Bash(git:*)", "--add-dir", "x", "--model", "m")
        cmd, env, stdin, _ = run_agent.build(a, self.dir, "do it", self.dir)
        self.assertEqual(cmd[-2:], ["--", "do it"])
        for flag in ("-p", "--disable-slash-commands", "--verbose", "--no-session-persistence"):
            self.assertIn(flag, cmd)
        self.assertEqual(cmd[cmd.index("--setting-sources") + 1], "project,local")
        self.assertEqual(cmd[cmd.index("--allowedTools") + 1], "Read,Bash(git:*)")
        self.assertIsNone(stdin)
        self.assertEqual(env, {})

    def test_claude_skills_and_user_config_kept_on_request(self):
        cmd, _, _, _ = run_agent.build(args("--skills", "--user-config"), self.dir, "x", self.dir)
        self.assertNotIn("--disable-slash-commands", cmd)
        self.assertNotIn("--setting-sources", cmd)

    def test_claude_refuses_a_prompt_too_long_for_a_command_line(self):
        with self.assertRaises(SystemExit):
            run_agent.build(args(), self.dir, "x" * (run_agent.ARG_LIMIT + 1), self.dir)

    def test_agy_long_prompt_goes_on_stdin(self):
        a = run_agent.parse_args(["agy", "--prompt-file", "p", "--out", "o", "--timeout", "300",
                                  "--add-dir", "D:\\w\\x"])
        cmd, _, stdin, notes = run_agent.build(a, self.dir, "y" * 40000, self.dir)
        self.assertEqual(cmd[-2:], ["-p", ""])
        self.assertIn("--input-format", cmd)
        self.assertEqual(cmd[cmd.index("--print-timeout") + 1], "270s")
        self.assertEqual(cmd[cmd.index("--add-dir") + 1], "D:/w/x")
        msg = json.loads(stdin.decode("utf-8"))
        self.assertEqual(msg["message"]["content"], "y" * 40000)
        self.assertTrue(any("GEMINI.md" in n for n in notes))

    def test_opencode_environment(self):
        a = run_agent.parse_args(["opencode", "--prompt-file", "p", "--out", "o",
                                  "--settings", "oc.json"])
        cmd, env, _, _ = run_agent.build(a, self.dir, "go", self.dir)
        self.assertEqual(cmd[-1], "go")
        self.assertIn("--auto", cmd)
        self.assertEqual(env["PWD"], self.dir)
        self.assertEqual(env["OPENCODE_DISABLE_CLAUDE_CODE"], "1")
        self.assertEqual(os.listdir(env["XDG_CONFIG_HOME"]), [])
        self.assertTrue(env["OPENCODE_CONFIG"].endswith("oc.json"))

    def test_seed_needs_fresh(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            args("--seed", "s")


class ExecuteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def run_stub(self, code, timeout=30, stdin=None):
        stub = Path(self.dir, "stub.py")
        stub.write_text(code, encoding="utf-8")
        return run_agent.execute([PY, str(stub)], self.dir, dict(os.environ), stdin, timeout,
                                 self.dir)

    def test_stdin_is_closed(self):
        rc, timed_out, _ = self.run_stub("import sys\nprint(repr(sys.stdin.read()))\n")
        self.assertEqual((rc, timed_out), (0, False))
        self.assertEqual(Path(self.dir, "stdout").read_text().strip(), "''")

    def test_stdin_fed_when_given(self):
        self.run_stub("import sys\nprint(sys.stdin.read())\n", stdin=b"hello\n")
        self.assertEqual(Path(self.dir, "stdout").read_text().strip(), "hello")

    def test_timeout_stops_the_process_tree(self):
        marker = Path(self.dir, "grandchild.txt")
        grandchild = Path(self.dir, "grandchild.py")
        grandchild.write_text("import pathlib, time\ntime.sleep(4)\n"
                              f"pathlib.Path({str(marker)!r}).write_text('alive')\n",
                              encoding="utf-8")
        code = ("import subprocess, sys, time\n"
                f"subprocess.Popen([sys.executable, {str(grandchild)!r}])\n"
                "time.sleep(60)\n")
        start = time.monotonic()
        rc, timed_out, _ = self.run_stub(code, timeout=2)
        self.assertEqual((rc, timed_out), (124, True))
        self.assertLess(time.monotonic() - start, 30)
        time.sleep(4)
        self.assertFalse(marker.exists(), "grandchild survived the time limit")

    def test_exit_status_kept(self):
        rc, timed_out, _ = self.run_stub("import sys\nsys.exit(3)\n")
        self.assertEqual((rc, timed_out), (3, False))


class GitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_fresh_workspace_and_changes(self):
        seed = Path(self.dir, "seed")
        seed.mkdir()
        (seed / "a.txt").write_text("one\n", encoding="utf-8")
        ws = run_agent.fresh(os.path.join(self.dir, "root"), str(seed))
        self.assertRegex(os.path.basename(ws), r"^[0-9a-f]{6}$")
        start = run_agent.head(ws)
        self.assertIsNotNone(start)
        Path(ws, "a.txt").write_text("two\n", encoding="utf-8")
        Path(ws, "new.txt").write_text("new\n", encoding="utf-8")
        diff = run_agent.changes(ws, start)
        self.assertIn("+two", diff)
        self.assertIn("new.txt", diff)
        status = subprocess.run(["git", "status", "--porcelain"], cwd=ws, capture_output=True,
                                text=True, check=False).stdout
        self.assertIn("?? new.txt", status, "the repository's own index was changed")


class MainTest(unittest.TestCase):
    def test_agy_print_timeout_counts_as_timed_out(self):
        log = json.dumps({"event": "result", "result": {"status": "ERROR", "response": "",
                                                        "finished_reason": "print_timeout"}})
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.txt").write_text("go", encoding="utf-8")
            out = Path(d, "out")
            orig_exec, orig_which = run_agent.execute, run_agent.shutil.which

            def fake_execute(cmd, cwd, env, stdin, timeout, out_dir):
                Path(out_dir, "stdout").write_text(log + "\n", encoding="utf-8")
                Path(out_dir, "stderr").write_text("", encoding="utf-8")
                return 3, False, 1.0

            run_agent.execute, run_agent.shutil.which = fake_execute, lambda name: PY
            try:
                with redirect_stdout(io.StringIO()):
                    rc = run_agent.main(["agy", "--prompt-file", str(Path(d, "p.txt")),
                                         "--out", str(out), "--cwd", d])
            finally:
                run_agent.execute, run_agent.shutil.which = orig_exec, orig_which
            meta = json.loads(Path(out, "meta.json").read_text(encoding="utf-8"))
            self.assertEqual(rc, 3)
            self.assertTrue(meta["timed_out"])


class LogTest(unittest.TestCase):
    def test_claude(self):
        evs = [{"type": "assistant", "message": {"content": [
                   {"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": "ls"}},
                   {"type": "tool_use", "id": "2", "name": "Read", "input": {"file_path": "a"}}]}},
               {"type": "user", "message": {"content": [
                   {"type": "tool_result", "tool_use_id": "2", "is_error": True, "content": "no"}]}},
               {"type": "result", "result": "waiting", "total_cost_usd": 0.005},
               {"type": "result", "result": "done", "total_cost_usd": 0.01}]
        calls = run_agent.tool_calls("claude", evs)
        self.assertEqual([c["error"] for c in calls], [None, "no"])
        self.assertEqual(run_agent.final_answer("claude", evs), "done")
        self.assertEqual(run_agent.cost("claude", evs), 0.01)

    def test_agy(self):
        evs = [{"step_update": {"step_type": "tool", "step_index": 2, "state": "ACTIVE",
                                "tool_name": "run_command", "tool_info": {"parameters": {"c": 1}}}},
               {"step_update": {"step_type": "tool", "step_index": 2, "state": "ERROR",
                                "tool_name": "run_command",
                                "tool_info": {"error": {"message": "denied"}}}},
               {"step_update": {"step_type": "tool", "step_index": 4, "state": "ACTIVE",
                                "tool_name": "run_command", "tool_info": {"parameters": {"c": 1}}}},
               {"event": "result", "result": {"response": "ok"}}]
        calls = run_agent.tool_calls("agy", evs)
        self.assertEqual(calls, [
            {"name": "run_command", "input": {"c": 1}, "error": "denied"},
            {"name": "run_command", "input": {"c": 1}, "error": None}])
        self.assertEqual(run_agent.final_answer("agy", evs), "ok")

    def test_opencode(self):
        evs = [{"type": "tool_use", "part": {"tool": "shell", "state": {
                   "status": "error", "input": {"command": "rm"}, "error": "Permission denied"}}},
               {"type": "text", "part": {"text": "note"}},
               {"type": "step_finish", "part": {"cost": 0.002, "reason": "tool-calls"}},
               {"type": "text", "part": {"text": "answer"}},
               {"type": "step_finish", "part": {"cost": 0.001, "reason": "stop"}}]
        self.assertEqual(run_agent.tool_calls("opencode", evs)[0]["error"], "Permission denied")
        self.assertEqual(run_agent.final_answer("opencode", evs), "answer")
        self.assertEqual(run_agent.cost("opencode", evs), 0.003)
        self.assertEqual(run_agent.final_answer("opencode", evs[:3]), "", "no stop step, no answer")


if __name__ == "__main__":
    unittest.main()
