"""Run and report the testing-spring-boot trigger evaluation described in README.md.

    python evaluate.py check                       # free: needs Git, but no agent
    python evaluate.py run STAGE --work DIR --limit USD
    python evaluate.py report STAGE --work DIR

DIR is outside the repository and outside the home directory. Every run is a paid session.
"""

import argparse
import hashlib
import json
import math
import os
import pathlib
import random
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = HERE.parents[2] / "skills"
RUNNER = SKILLS / "running-agent-clis" / "scripts" / "run_agent.py"
FIXTURE = HERE.parent / "threat-model" / "fixtures" / "orders-api"
SKILL, MODEL = "testing-spring-boot", "claude-haiku-5-5"
REQUESTS = json.loads((HERE / "requests.json").read_text(encoding="utf-8"))
ARMS = ("current", "absent", "told")
STAGES = {  # production requests, requests that ask for a test, runs of each per arm
    "pilot": (["validation", "paging"], ["asks-404"], 1),
    "main": (list(REQUESTS["production"]), list(REQUESTS["asks"]), 4),
}
CAP = 0.25  # USD; no run may cost more
ALLOW = ["Skill", "Read(./**)", "Edit(./**)", "Write(./**)"]
DENY = ["Bash", "PowerShell", "Agent", "ListAgents", "SendMessage", "WebFetch", "WebSearch"]


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def build(repo, arm):
    """A new repository holding the service and every skill but, in one arm, the one under test."""
    left_out = ["__pycache__"] + ([SKILL] if arm == "absent" else [])
    shutil.copytree(FIXTURE, repo)
    shutil.copytree(SKILLS, repo / ".claude" / "skills", ignore=shutil.ignore_patterns(*left_out))
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    for args in (["init", "-q", "-b", "main"], ["add", "-A"],
                 ["-c", "user.name=Sam Example", "-c", "user.email=sam", "commit", "-q", "-m",
                  "feat: add the orders service"]):
        subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True,
                       stdin=subprocess.DEVNULL)


def snapshot(repo):
    return {f.relative_to(repo).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in repo.rglob("*") if f.is_file() and ".git" not in f.relative_to(repo).parts}


def changed(before, after):
    return sorted(f for f in {*before, *after} if before.get(f) != after.get(f))


def is_test(path):
    return "src/test/" in path.replace("\\", "/")


def order(calls):
    """Positions of the first load of the skill and of the first edit of a test, or None."""
    load = edit = None
    for i, call in enumerate(calls):
        if call.get("error"):
            continue
        given = call.get("input") or {}
        if load is None and call["name"] == "Skill" and given.get("skill") == SKILL:
            load = i
        if edit is None and call["name"] in ("Edit", "Write") and is_test(
                str(given.get("file_path"))):
            edit = i
    return load, edit


def fewer(x, y, n):
    """One-sided Fisher probability of y or fewer of n when x of n is the other arm's count."""
    return sum(math.comb(n, k) * math.comb(n, x + y - k) for k in range(max(0, x + y - n), y + 1)
               ) / math.comb(2 * n, x + y)


def plan(stage):
    production, asks, runs = STAGES[stage]
    jobs = []
    for n in range(1, runs + 1):
        block = [(r, a, n) for r in production for a in ARMS] + [(r, "current", n) for r in asks]
        random.Random(n).shuffle(block)
        jobs += block
    return jobs


def prompt_for(request, arm):
    text = REQUESTS["production"].get(request) or REQUESTS["asks"][request]
    return f"{text}.{REQUESTS['told']}" if arm == "told" else text


def agent(prompt, out, repo):
    subprocess.run([sys.executable, str(RUNNER), "claude", "--prompt-file", str(prompt), "--out",
                    str(out), "--cwd", str(repo), "--model", MODEL, "--timeout", "600", "--skills",
                    "--allow", ",".join(ALLOW), "--extra=--disallowedTools",
                    f"--extra={','.join(DENY)}", "--extra=--max-budget-usd", f"--extra={CAP}"],
                   capture_output=True, stdin=subprocess.DEVNULL, check=False)


def run(stage, work, limit, start=agent):
    out, lock = work / "runs" / stage, threading.Lock()
    state = {"spent": 0.0, "running": 0, "skipped": 0}

    def one(job):
        request, arm, n = job
        dest = out / f"{request}.{arm}.{n}"
        if (dest / "changed.json").exists():
            return
        with lock:
            if state["spent"] + (state["running"] + 1) * CAP > limit:
                state["skipped"] += 1
                return
            state["running"] += 1
        cost = CAP
        try:
            repo = work / "w" / secrets.token_hex(3) / "orders-api"
            repo.parent.mkdir(parents=True)
            dest.mkdir(parents=True, exist_ok=True)
            build(repo, arm)
            before = snapshot(repo)
            (dest / "prompt.txt").write_text(prompt_for(request, arm), encoding="utf-8")
            start(dest / "prompt.txt", dest, repo)
            cost = json.loads(read(dest / "meta.json")).get("cost_usd") or CAP
            (dest / "changed.json").write_text(json.dumps(changed(before, snapshot(repo))),
                                               encoding="utf-8")
        finally:
            with lock:
                state["running"] -= 1
                state["spent"] += cost

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, plan(stage)))
    done = len(list(out.glob("*/changed.json")))
    print(f"{stage}: {done} of {len(plan(stage))} runs; spent USD {state['spent']:.2f}; "
          f"{state['skipped']} not started, to stay under the limit")


def results(stage, work):
    """One row per finished run: what it loaded and what it changed."""
    rows = []
    home, own = (p.as_posix().lower() for p in (pathlib.Path.home(), work / "w"))
    for folder in sorted((work / "runs" / stage).glob("*/changed.json")):
        name = folder.parent.name
        request, arm, _ = name.split(".")
        files, meta = json.loads(read(folder)), json.loads(read(folder.parent / "meta.json"))
        calls = [json.loads(line) for line in read(folder.parent / "tools.jsonl").splitlines()]
        load, edit = order(calls)
        for call in calls:
            used = re.sub(r"[\\/]+", "/", json.dumps(call["input"])).lower().replace(own, "")
            if not call.get("error") and (home in used or "/evals/" in used):
                print("may have looked outside its workspace:", name)
        if meta["exit"] or meta["timed_out"]:
            print("failed run:", name)
        rows.append({"name": name, "request": request, "arm": arm, "load": load is not None,
                     "test": any(map(is_test, files)),
                     "main": any("src/main/" in f for f in files),
                     "late": load is not None and edit is not None and edit < load,
                     "failed": bool(meta["exit"] or meta["timed_out"]),
                     "cost": meta.get("cost_usd") or 0, "time": meta["elapsed"]})
    return rows


def decide(rows):
    """The rule in README.md, applied to the main stage's production requests."""
    by_arm = {a: [r for r in rows if r["arm"] == a and r["request"] in REQUESTS["production"]]
              for a in ARMS}
    unneeded = {a: sum(r["load"] and not r["test"] for r in by_arm[a]) for a in ARMS}
    wrote = {a: sum(r["test"] for r in by_arm[a]) for a in ARMS}
    tune = max(unneeded["current"], unneeded["told"]) >= 4
    p = fewer(wrote["current"], wrote["absent"], len(by_arm["current"]))
    return unneeded, wrote, tune, p


def report(stage, work):
    rows = results(stage, work)
    print(f"{'request':16}{'arm':9}{'runs':>5}{'loaded':>8}{'tests':>7}{'unneeded':>10}{'missed':>8}")
    for request, arm in sorted({(r["request"], r["arm"]) for r in rows}):
        mine = [r for r in rows if (r["request"], r["arm"]) == (request, arm)]
        print(f"{request:16}{arm:9}{len(mine):>5}{sum(r['load'] for r in mine):>8}"
              f"{sum(r['test'] for r in mine):>7}"
              f"{sum(r['load'] and not r['test'] for r in mine):>10}"
              f"{sum(r['test'] and not r['load'] for r in mine):>8}")
    print("changed no production code:",
          [r["name"] for r in rows if not r["main"] and r["request"] in REQUESTS["production"]])
    print("loaded after the first test edit:", [r["name"] for r in rows if r["late"]])
    print(f"USD {sum(r['cost'] for r in rows):.2f}; "
          f"{sum(r['time'] for r in rows) / max(len(rows), 1):.0f} s a run")
    if stage == "pilot":
        return
    if len(rows) != len(plan(stage)) or any(r["failed"] for r in rows):
        print("no decision: a run is missing or failed")
        return
    asked = sum(r["load"] for r in rows if r["request"] in REQUESTS["asks"])
    if asked < 4:
        print(f"no decision: the skill loaded in only {asked} of 8 runs that ask for a test")
        return
    unneeded, wrote, tune, p = decide(rows)
    print("loads without a test:", unneeded, "; runs that wrote a test:", wrote)
    print("tune the description:", "yes" if tune else "no")
    print(f"the skill makes the agent write tests: {'yes' if p < 0.05 else 'not shown'} (p = {p:.3f})")


def stand_in(prompt, out, repo):
    """In place of an agent, in check: loads the skill if it is there, and tests unless told not to."""
    told, calls = "Leave the tests" in read(prompt), []
    if (repo / ".claude" / "skills" / SKILL / "SKILL.md").exists():
        calls.append({"name": "Skill", "input": {"skill": SKILL}, "error": None})
    code = repo / "src/main/java/com/example/orders/Order.java"
    code.write_text(read(code) + "\n", encoding="utf-8")
    if not told:
        test = repo / "src/test/java/com/example/orders/NewTest.java"
        test.write_text("class NewTest {}\n", encoding="utf-8")
        calls.append({"name": "Write", "input": {"file_path": str(test)}, "error": None})
    (out / "tools.jsonl").write_text("\n".join(map(json.dumps, calls)), encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(
        {"cost_usd": 0.01, "exit": 0, "timed_out": False, "elapsed": 1}), encoding="utf-8")


def check():
    """Check the requests, the measures and the rule without starting an agent."""
    for text in REQUESTS["production"].values():
        assert "test" not in text.lower() and not text.endswith("."), text
    for text in REQUESTS["asks"].values():
        assert "test" in text.lower(), text
    load = {"name": "Skill", "input": {"skill": SKILL}, "error": None}
    edit = {"name": "Edit", "input": {"file_path": "D:\\x\\src\\test\\java\\ATest.java"}}
    assert order([load, edit]) == (0, 1) and order([edit, load]) == (1, 0)
    assert order([{**load, "error": "denied"}, {**load, "input": {"skill": "other"}}]) == (None, None)
    assert changed({"a": 1, "b": 1}, {"a": 2, "c": 1}) == ["a", "b", "c"]
    assert abs(fewer(3, 0, 4) - 1 / 14) < 1e-9
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        work = pathlib.Path(tmp).resolve()
        run("pilot", work, CAP / 2, stand_in)
        assert not list(work.glob("runs/*/*/changed.json")), "the limit was not kept"
        run("pilot", work, 100, stand_in)
        rows = results("pilot", work)
        report("pilot", work)
        for repo in work.glob("w/*/orders-api"):
            assert (repo / ".claude" / "skills" / "threat-model" / "SKILL.md").exists()
    assert len(rows) == len(plan("pilot")) and all(r["main"] and not r["late"] for r in rows)
    for r in rows:
        assert (r["load"], r["test"]) == (r["arm"] != "absent", r["arm"] != "told"), r["name"]
    rows = [{"request": r, "arm": a, "load": a != "absent", "test": True}
            for r, a, _ in plan("main")]
    unneeded, wrote, tune, p = decide(rows)
    assert not tune and set(unneeded.values()) == {0} and set(wrote.values()) == {32} and p > 0.05
    for r in [r for r in rows if r["arm"] == "told"][:4]:
        r["test"] = False
    assert decide(rows)[2]
    for r in [r for r in rows if r["arm"] == "absent"][:8]:
        r["test"] = False
    assert decide(rows)[3] < 0.05
    for stage in STAGES:
        print(stage, MODEL, len(plan(stage)), "runs, at most USD", f"{len(plan(stage)) * CAP:.2f}")
    print("ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", maxsplit=1)[0])
    parser.add_argument("action", choices=["check", "run", "report"])
    parser.add_argument("stage", nargs="?", choices=list(STAGES))
    parser.add_argument("--work", type=pathlib.Path)
    parser.add_argument("--limit", type=float)
    a = parser.parse_args()
    if a.action == "check":
        check()
        return
    if not a.stage or not a.work:
        parser.error("STAGE and --work are needed")
    if a.action == "report":
        report(a.stage, a.work.resolve())
        return
    if a.limit is None:
        parser.error("run needs --limit")
    run(a.stage, a.work.resolve(), a.limit)


if __name__ == "__main__":
    main()
