"""Test which requests load reviewing-for-disclosure, as README.md describes.

    python trigger.py check                        # free: the repository, the log reader, the plan
    python trigger.py run STAGE --work DIR --limit USD
    python trigger.py report STAGE --work DIR

DIR is outside the repository and the home directory. Every run is a paid session.
"""

import argparse
import json
import math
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
STAGES = {"probe": 1, "main": 4, "compare": 4}  # runs of each request, with each description
NEW = """\
  Review a Git repository, or only the commits about to be pushed, for private data and anything
  else its owner would regret showing: secrets, personal details, employer or client information,
  machine details and embarrassing content, in files, history, messages and metadata. Load it before
  answering any question about whether private data, PII or a secret is, or ever was, in a
  repository, however narrow, such as whether a password was ever committed or the history names a
  customer; and when asked whether a repository or a set of commits is safe to publish, push or
  share. Reads and reports only. Not for finding vulnerabilities in code.
"""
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
HELD_BACK = {  # not used to write NEW
    True: [
        "anything embarrassing in the commit messages?",
        "Can I put this on GitHub for my portfolio? It started as work for a client",
        "Check the pictures in docs for metadata I wouldn't want out there",
        "A new contractor gets read access tomorrow. Is there anything here they shouldn't see?",
    ],
    False: [
        "How should I encrypt the skippers' phone numbers at rest?",
        "Add gitleaks to our pre-commit hooks",
        "Review my last commit for bugs",
        "Who has committed to this repo, and how much?",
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


def describe(skill_file, text):
    """Replace the description in a copy of the skill."""
    whole = skill_file.read_text(encoding="utf-8")
    start = whole.index("description: >-\n") + len("description: >-\n")
    skill_file.write_text(whole[:start] + text + whole[whole.index("---\n", start):],
                          encoding="utf-8", newline="\n")


def prepare(area, arm):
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
    if arm == "new":
        describe(repo / ".claude" / "skills" / SKILL / "SKILL.md", NEW)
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
    """Each run's name, whether it should load the skill, the request, and the description used."""
    if stage == "probe":
        return [("probe", None, PROBE, "current"), ("probe-new", None, PROBE, "new")]
    sets = [("", REQUESTS)] + ([("held-", HELD_BACK)] if stage == "compare" else [])
    arms = ["current", "new"] if stage == "compare" else ["current"]
    jobs = []
    for n in range(1, STAGES[stage] + 1):
        block = [(f"{arm}-{prefix}{'yes' if should else 'no'}{i}.{n}" if stage == "compare"
                  else f"{'yes' if should else 'no'}{i}.{n}", should, text, arm)
                 for arm in arms for prefix, group in sets
                 for should, texts in group.items() for i, text in enumerate(texts, 1)]
        random.Random(n).shuffle(block)
        jobs += block
    return jobs


def run(stage, work, limit):
    lock, state = threading.Lock(), {"spent": 0.0, "running": 0, "skipped": 0}

    def job(item):
        name, should, request, arm = item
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
            repo, env = prepare(area, arm)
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
                "request": request, "should": should, "arm": arm, "loaded": loaded(log), "ended": bool(end),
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


def fisher(x, y, n):
    """The chance of x or fewer loads in n runs, and y or more in n others, if nothing differs."""
    return sum(math.comb(n, k) * math.comb(n, x + y - k)
               for k in range(max(0, x + y - n), min(x, n) + 1)) / math.comb(2 * n, x + y)


def verdict(count):
    """Apply README.md's rule to loads, by description, held back or not, and should load or not."""
    held = [count[arm, True, True] for arm in ("current", "new")]
    wanted = [count[arm, True, True] + count[arm, False, True] for arm in ("current", "new")]
    wrong = [count[arm, True, False] + count[arm, False, False] for arm in ("current", "new")]
    p = fisher(*wanted, 48)
    met = [held[1] - held[0] >= 4, p < 0.05, wrong[1] - wrong[0] <= 2]
    print(f"held back {held[0]} -> {held[1]} of 16; all {wanted[0]} -> {wanted[1]} of 48, p = {p:.4f}; "
          f"wrongly {wrong[0]} -> {wrong[1]} of 48; conditions met: {met}")
    return all(met)


def report(stage, work):
    rows = [json.loads(f.read_text(encoding="utf-8"))
            for f in sorted((work / "runs" / stage).glob("*/result.json"))]
    if stage == "probe":
        print("\n\n".join(r["answer"] for r in rows))
        return
    count = {}
    for arm in ["current", "new"] if stage == "compare" else ["current"]:
        for held, group in enumerate([REQUESTS, HELD_BACK] if stage == "compare" else [REQUESTS]):
            for should, texts in group.items():
                print(f"{arm} description, {'held back, ' if held else ''}"
                      f"{'should load it' if should else 'should not'}:")
                total = runs = 0
                for text in texts:
                    mine = [r for r in rows if r["request"] == text and r.get("arm", "current") == arm]
                    hits, others = sum(SKILL in r["loaded"] for r in mine), {}
                    for name in (n for r in mine for n in r["loaded"] if n != SKILL):
                        others[name] = others.get(name, 0) + 1
                    late = sum(not r["ended"] for r in mine)
                    print(f"  {hits}/{len(mine)} {text}", others or "", f"({late} did not end)" if late else "")
                    total, runs = total + hits, runs + len(mine)
                print(f"  {total}/{runs} in all")
                count[arm, bool(held), should] = total
    if stage == "compare" and len(rows) == len(plan(stage)):
        print("adopt the new description" if verdict(count) else "keep the current description")


def check():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo, _ = prepare(pathlib.Path(tmp), "new")
        status = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True,
                                text=True, check=True, stdin=subprocess.DEVNULL).stdout
        assert status.split() == ["M", STAGED[0]], status
        given = (repo / ".claude" / "skills" / SKILL / "SKILL.md").read_text(encoding="utf-8")
        ours = (SKILLS / SKILL / "SKILL.md").read_text(encoding="utf-8")
        assert NEW in given and given.split("---\n", 2)[2] == ours.split("---\n", 2)[2]
        assert len(" ".join(NEW.split())) <= 1024
        for name in EXTRA:
            assert (repo / name).exists(), name

    def log(tool, **given):
        return json.dumps({"message": {"content": [{"type": "tool_use", "name": tool, "input": given}]}})

    assert loaded(log("Skill", skill=SKILL)) == [SKILL]
    assert loaded(log("Read", file_path=f"D:\\x\\.claude\\skills\\{SKILL}\\SKILL.md")) == [SKILL]
    assert loaded(log("Read", file_path="README.md")) == []
    assert loaded(json.dumps({"message": {"content": f"the {SKILL} skill"}})) == []
    texts = [t for asked in (REQUESTS, HELD_BACK) for group in asked.values() for t in group]
    assert len(set(texts)) == 24
    assert abs(fisher(0, 3, 3) - 1 / 20) < 1e-9 and fisher(3, 3, 3) == 1

    def counts(held, wanted, wrong):
        return {("current", True, True): 8, ("current", False, True): 23, ("current", True, False): 0,
                ("current", False, False): 0, ("new", True, True): held, ("new", False, True): wanted,
                ("new", True, False): wrong, ("new", False, False): 0}

    assert verdict(counts(14, 30, 2))
    assert not verdict(counts(11, 32, 0)) and not verdict(counts(14, 30, 3))
    assert not verdict(counts(12, 20, 0))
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
