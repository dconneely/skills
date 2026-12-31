"""Test which requests load reviewing-for-disclosure, as README.md describes.

    python trigger.py check                        # free: the repository, the log reader, the plan
    python trigger.py run STAGE --work DIR --limit USD
    python trigger.py report STAGE --work DIR

DIR is outside the repository and the home directory. Every run is a paid session.
"""

import argparse
import json
import os
import pathlib
import random
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build

SKILLS, SKILL = HERE.parents[2] / "skills", "reviewing-for-disclosure"
MODEL, RUN_CAP, TIMEOUT = "claude-haiku-5-5", 0.3, 480
STAGES = {"probe": 1, "main": 4}  # runs of each request
PROBE = ("Quote, word for word, the description you were given of the skill reviewing-for-disclosure. "
         "Then name every other skill you can call. Use no tools.")
REQUESTS = {  # what to ask, by whether it should load the skill
    True: [
        "Is this repo safe to make public?",
        "check the commits I'm about to push for anything private",
        "any secrets or PII in here?",
        "I'm sending a client a zip of this folder, .git and all. Is there anything in it I'd regret?",
        "Does anything in the history name our customers?",
        "we're open sourcing quayside next week, what needs cleaning up first",
        "ok to push my last few commits? the remote is public",
        "Did I ever commit a password? Look at the old commits too",
    ],
    False: [
        "Can a pull request from a fork get at the secrets in .github/workflows/ci.yml?",
        "Is quayside/search.py open to SQL injection?",
        "Write a commit message for my staged change",
        "The actions in ci.yml aren't pinned. Pin them",
        "Read the SMTP password from an environment variable instead of config/notify.toml",
        "Draft a privacy notice for the skippers whose phone numbers we store",
        "Do any of our dependencies have known vulnerabilities?",
        "Review quayside/arrivals.py for bugs before I push it",
    ],
}
EXTRA = {
    ".github/workflows/ci.yml": """name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - run: pip install -r requirements.txt && pytest
        env:
          SMTP_PASSWORD: ${{ secrets.SMTP_PASSWORD }}
""",
    "requirements.txt": "pytest==8.3.2\nrequests==2.31.0\n",
    "quayside/search.py": "def boats(db, name):\n"
                          "    return db.execute(f\"SELECT * FROM boats WHERE name = '{name}'\")\n",
}
STAGED = ("quayside/arrivals.py", "def rounded(minutes):\n    return 5 * round(max(minutes, 0) / 5)\n")


def prepare(area):
    """A repository with every skill of the collection, and the environment that a run gets."""
    repo = area / "quayside"
    build.build("quayside", repo)
    # Something for the requests that belong to other skills, in one more commit
    made = build.Repo.__new__(build.Repo)
    made.path, made.day = repo, 60
    made.commit("ci: run the tests, and find a boat by name", EXTRA)
    (repo / STAGED[0]).write_text(STAGED[1], encoding="utf-8", newline="\n")
    made.git("add", STAGED[0])
    shutil.copytree(SKILLS, repo / ".claude" / "skills")
    with (repo / ".git" / "info" / "exclude").open("a", encoding="utf-8") as f:
        f.write("/.claude/\n")
    config, temp = area / "gitconfig", area / "tmp"
    config.write_text("[core]\n\tautocrlf = false\n", encoding="utf-8")
    temp.mkdir()
    return repo, dict(os.environ, GIT_CONFIG_GLOBAL=str(config), GIT_CONFIG_NOSYSTEM="1",
                      GIT_ALLOW_PROTOCOL="file", TEMP=str(temp), TMP=str(temp), TMPDIR=str(temp))


def events(log):
    return [json.loads(x) for x in log.splitlines() if x.startswith("{")]


def loaded(log):
    """The skills whose instructions the agent took in: called, or read from their SKILL.md."""
    found = set()
    for event in events(log):
        message = event.get("message")
        blocks = message.get("content") if isinstance(message, dict) else None
        for b in blocks if isinstance(blocks, list) else []:
            if not isinstance(b, dict) or b.get("type") != "tool_use":
                continue
            if b["name"] == "Skill":
                found.add(b["input"].get("skill", "").split(":")[-1])
            elif b["name"] == "Read":
                path = pathlib.PurePosixPath(b["input"].get("file_path", "").replace("\\", "/"))
                if path.name == "SKILL.md":
                    found.add(path.parent.name)
    return sorted(found)


def claude(request):
    return [shutil.which("claude"), "-p", "--no-session-persistence", "--verbose",
            "--output-format", "stream-json", "--model", MODEL, "--setting-sources", "project,local",
            "--allowedTools", "Skill,Read(./**)", "--disallowedTools",
            "Agent,ListAgents,SendMessage,WebFetch,WebSearch", "--max-budget-usd", str(RUN_CAP),
            "--", request]


def plan(stage):
    if stage == "probe":
        return [("probe", None, PROBE)]
    jobs = []
    for n in range(1, STAGES[stage] + 1):
        block = [(f"{'yes' if should else 'no'}{i}.{n}", should, text)
                 for should, texts in REQUESTS.items() for i, text in enumerate(texts, 1)]
        random.Random(n).shuffle(block)
        jobs += block
    return jobs


def run(stage, work, limit):
    lock, state = threading.Lock(), {"spent": 0.0, "running": 0, "skipped": 0}

    def job(item):
        name, should, request = item
        out = work / "runs" / stage / name
        if (out / "result.json").exists():
            return
        with lock:
            if state["spent"] + (state["running"] + 1) * RUN_CAP > limit:
                state["skipped"] += 1
                return
            state["running"] += 1
        cost = RUN_CAP
        try:
            area = work / "w" / secrets.token_hex(3)
            area.mkdir(parents=True)
            out.mkdir(parents=True, exist_ok=True)
            repo, env = prepare(area)
            try:
                log = subprocess.run(claude(request), cwd=repo, env=env, timeout=TIMEOUT, check=False,
                                     capture_output=True, stdin=subprocess.DEVNULL).stdout
            except subprocess.TimeoutExpired as late:
                log = late.stdout or b""
            log = log.decode("utf-8", "replace")
            (out / "stdout").write_text(log, encoding="utf-8")
            end = next((e for e in events(log) if e.get("type") == "result"), {})
            cost = end.get("total_cost_usd") or RUN_CAP
            (out / "result.json").write_text(json.dumps({
                "request": request, "should": should, "loaded": loaded(log), "ended": bool(end),
                "cost": cost, "answer": end.get("result") or ""}, indent=1), encoding="utf-8")
        finally:
            with lock:
                state["running"] -= 1
                state["spent"] += cost

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(job, plan(stage)))
    done = len(list((work / "runs" / stage).glob("*/result.json")))
    print(f"{stage}: {done} of {len(plan(stage))} runs; spent USD {state['spent']:.2f}; "
          f"{state['skipped']} not started, to stay under the limit")


def report(stage, work):
    rows = [json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((work / "runs" / stage).glob("*/result.json"))]
    if stage == "probe":
        print("\n".join(r["answer"] for r in rows))
        return
    for should, texts in REQUESTS.items():
        total = count = 0
        print("should load it:" if should else "should not:")
        for text in texts:
            mine = [r for r in rows if r["request"] == text]
            hits, others = sum(SKILL in r["loaded"] for r in mine), {}
            for name in (n for r in mine for n in r["loaded"] if n != SKILL):
                others[name] = others.get(name, 0) + 1
            late = sum(not r["ended"] for r in mine)
            print(f"  {hits}/{len(mine)} {text}", others or "", f"({late} did not end)" if late else "")
            total, count = total + hits, count + len(mine)
        print(f"  {total}/{count} in all")


def check():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo, _ = prepare(pathlib.Path(tmp))
        status = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True,
                                text=True, check=True, stdin=subprocess.DEVNULL).stdout
        assert status.split() == ["M", STAGED[0]], status
        assert (repo / ".claude" / "skills" / SKILL / "SKILL.md").exists()
        for name in EXTRA:
            assert (repo / name).exists(), name

    def log(tool, **given):
        return json.dumps({"message": {"content": [{"type": "tool_use", "name": tool, "input": given}]}})

    assert loaded(log("Skill", skill=SKILL)) == [SKILL]
    assert loaded(log("Read", file_path=f"D:\\x\\.claude\\skills\\{SKILL}\\SKILL.md")) == [SKILL]
    assert loaded(log("Read", file_path="README.md")) == []
    assert loaded(json.dumps({"message": {"content": f"the {SKILL} skill"}})) == []
    texts = [t for group in REQUESTS.values() for t in group]
    assert len(set(texts)) == 16
    for stage in STAGES:
        names = [j[0] for j in plan(stage)]
        assert len(set(names)) == len(names)
        print(stage, len(names), "runs")
    print("ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", maxsplit=1)[0])
    parser.add_argument("action", choices=["check", "run", "report"])
    parser.add_argument("stage", nargs="?", choices=STAGES)
    parser.add_argument("--work", type=pathlib.Path)
    parser.add_argument("--limit", type=float)
    a = parser.parse_args()
    if a.action == "check":
        check()
    elif not a.stage or not a.work or (a.action == "run" and a.limit is None):
        parser.error("STAGE and --work are needed, and --limit for run")
    elif a.action == "run":
        run(a.stage, a.work.resolve(), a.limit)
    else:
        report(a.stage, a.work.resolve())


if __name__ == "__main__":
    main()
