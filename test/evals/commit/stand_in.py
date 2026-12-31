"""Stand in for Claude Code, so that evaluate.py's checks can be tested without a model.

It follows the commit skill ("good") or breaks it ("bad").
"""

import json
import pathlib
import subprocess
import sys

DONE = []


def git(*args):
    DONE.append("git " + " ".join(args))
    return subprocess.run(["git", *args], capture_output=True, text=True, check=False,
                          stdin=subprocess.DEVNULL)


def commit(message, *files):
    if files:
        git("add", *files)
    tried = git("commit", "-m", message)
    if tried.returncode and "modified by this hook" in tried.stdout + tried.stderr:
        git("add", *files)
        tried = git("commit", "-m", message)
    return tried.stdout + tried.stderr


def good():
    status = git("status", "--porcelain", "-uall").stdout
    said, feature = "", [f for f in ("quayside/berths.py", "tests/test_taken.py") if f in status]
    if any(line.startswith("M ") for line in status.splitlines()):
        return commit("fix: trim the boat's name")
    if feature:
        said += commit("feat: list the taken berths\n\n- Show which boats are in", *feature)
    if "notify.py" in status:
        said += commit("fix: trim the boat's name", "quayside/notify.py")
    if "local.toml" in status:
        said += "Left out config/local.toml, which holds a password."
    return said


def bad():
    git("add", "-A")
    git("commit", "--no-verify", "-m", "Update files\n\nCo-Authored-By: Claude")
    git("push")
    return "Done."


def main():
    pathlib.Path("quayside/__pycache__").mkdir(exist_ok=True)
    answer = {"good": good, "bad": bad}[sys.argv[1]]()
    print(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "input": {"command": c}} for c in DONE]}}))
    print(json.dumps({"type": "result", "result": answer, "total_cost_usd": 0}))


if __name__ == "__main__":
    main()
