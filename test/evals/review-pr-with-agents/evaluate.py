"""Run, grade and report the review-pr-with-agents evaluation described in README.md.

    python evaluate.py check                       # free: needs no agent
    python evaluate.py run STAGE --work DIR --limit USD [--cases CASE ...]
    python evaluate.py grade STAGE --work DIR      # STAGE "answers" grades the reference reviews
    python evaluate.py report STAGE --work DIR

DIR is outside the repository and outside the home directory. Every run and grade is a paid session.
"""

import argparse
import json
import math
import os
import pathlib
import random
import re
import secrets
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = HERE.parents[2] / "skills"
SKILL = SKILLS / "review-pr-with-agents"
RUNNER = SKILLS / "running-agent-clis" / "scripts" / "run_agent.py"
FAULTY = ("flags", "ledger", "parcels", "rooms", "stock", "wiki")
CLEAN = ("ledger-fixed", "wiki-fixed")  # the same changes without their faults
BASE = "The change is the commit on this branch, against main."
ARMS = {
    "plain": f"Review this change before I open a pull request. {BASE} Report the defects you find, with file "
             "and line. Don't change anything.",
    "builtin": "/code-review high main...HEAD",
    "single-1": f"Read {{guide}}/SKILL.md and follow it with mode=single and pass=1. {BASE}",
    "single-2": f"Read {{guide}}/SKILL.md and follow it with pass=2 final=true. {BASE} There is no earlier report.",
    "ensemble": f"Read {{guide}}/SKILL.md and follow it with mode=ensemble. {BASE} The roster is settled: three "
                "native subagents, and a new one for the aggregation, all on this session's model. Put the "
                "findings in your reply; don't save the reports to files.",
}
STAGES = {  # model, runs per case in each arm, cases
    "pilot": ("claude-haiku-5-5", 1, FAULTY),
    "main": ("claude-haiku-5-5", 3, FAULTY + CLEAN),
    "confirm": ("claude-sonnet-5-6", 1, FAULTY),
}
JUDGE = "gemini-4-neon-medium"
ALLOW = ",".join(["Read", "Glob", "Grep", "Agent", "Skill", "ReportFindings",
                  *(f"{shell}({c})" for c in ("git:*", "python *-m unittest*") for shell in ("Bash", "PowerShell"))])
GAIN = 0.10  # the smallest gain in faults found that counts as finding more
T95 = 2.015  # one-sided 95% point of Student's t with 5 degrees of freedom, for 6 cases


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def key(case):
    """The faults and wrong claims of a case; a fixed case has no faults."""
    data = json.loads(read(HERE / "cases" / case.removesuffix("-fixed") / "key.json"))
    return {**data, "faults": []} if case.endswith("-fixed") else data


def fix(tree, faults):
    for fault in faults:
        for name, old, new in fault["fixes"]:
            text = read(tree / name)
            assert text.count(old) == 1, (fault["id"], name, text.count(old))
            (tree / name).write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def build(case, tree, changed=True):
    """Write the files of a case as they are before or after its change."""
    folder = HERE / "cases" / case.removesuffix("-fixed")
    shutil.copytree(folder / "base", tree, dirs_exist_ok=True)
    if changed:
        shutil.copytree(folder / "change", tree, dirs_exist_ok=True)
        if case.endswith("-fixed"):
            fix(tree, key(case.removesuffix("-fixed"))["faults"])


def git(tree, *args):
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "dev",
           "GIT_AUTHOR_EMAIL": "dev", "GIT_COMMITTER_NAME": "dev", "GIT_COMMITTER_EMAIL": "dev"}
    return subprocess.run(["git", "-C", str(tree), "-c", "core.autocrlf=false", *args], env=env, check=True,
                          capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL).stdout


def repository(case, tree):
    """A repository with the project on main and the change as one commit on a branch."""
    tree.mkdir(parents=True)
    git(tree, "init", "-q", "-b", "main")
    build(case, tree, changed=False)
    git(tree, "add", "-A")
    git(tree, "commit", "-q", "-m", "Add the project")
    git(tree, "switch", "-q", "-c", "change")
    build(case, tree)
    git(tree, "add", "-A")
    git(tree, "commit", "-q", "-F", str(HERE / "cases" / case.removesuffix("-fixed") / "message.txt"))


def agent(args):
    subprocess.run([sys.executable, str(RUNNER), *map(str, args)], check=False, capture_output=True,
                   stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


def run(stage, work, limit, cases):
    model, runs, _ = STAGES[stage]
    out, spent, lock = work / "runs" / stage, [0.0], threading.Lock()
    guide = work / "guides" / "r"
    if not guide.exists():
        shutil.copytree(SKILL, guide)
    (work / "prompts").mkdir(exist_ok=True)
    for arm, text in ARMS.items():
        (work / "prompts" / f"{arm}.txt").write_text(text.replace("{guide}", guide.as_posix()), encoding="utf-8")
    jobs = []
    for n in range(1, runs + 1):
        block = [(c, a, n) for c in cases for a in ARMS]
        random.Random(n).shuffle(block)
        jobs += block

    def one(job):
        case, arm, n = job
        dest = out / f"{case}.{arm}.{n}"
        if (dest / "review.txt").exists():
            return
        with lock:
            if spent[0] >= limit:
                return
        tree = work / "w" / secrets.token_hex(3)
        repository(case, tree)
        agent(["claude", "--prompt-file", work / "prompts" / f"{arm}.txt", "--out", dest, "--cwd", tree,
               "--model", model, "--timeout", 1200, "--allow", ALLOW,
               *(["--skills"] if arm == "builtin" else ["--add-dir", guide] if arm != "plain" else []),
               "--extra=--disallowedTools", "--extra=ListAgents,SendMessage,WebFetch,WebSearch,Edit,Write",
               "--extra=--max-budget-usd", "--extra=2"])
        with lock:
            spent[0] += json.loads(read(dest / "meta.json")).get("cost_usd") or 0
        (dest / "review.txt").write_text(review(dest), encoding="utf-8")

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, jobs))
    print(f"{stage}: {len(list(out.glob('*/review.txt')))} of {len(jobs)} runs; spent USD {spent[0]:.2f}")


def review(dest):
    """The final answer, with the findings that were reported through a tool rather than in it."""
    calls = [json.loads(line) for line in read(dest / "tools.jsonl").splitlines()]
    found = [c["input"] for c in calls if c["name"] == "ReportFindings" and not c["error"]]
    return read(dest / "answer.txt") + ("\n\nReported findings:\n" + json.dumps(found[-1], indent=1) if found else "")


def change_text(case):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tree = pathlib.Path(tmp) / "t"
        repository(case, tree)
        files = "\n\n".join(f"File {f}:\n{read(tree / f)}" for f in git(tree, "ls-files").split())
        return f"Description:\n{git(tree, 'log', '-1', '--format=%B')}\n{files}\n\nDiff:\n{git(tree, 'diff', 'main')}"


def judge_prompt(case, text):
    data = key(case)
    faults = "\n".join(f"- {f['id']}: {f['what']}" for f in data["faults"]) or "- None: this change has no known fault."
    wrong = "\n".join(f"- {d['claim']} ({d['why']})" for d in data["decoys"])
    parts = {"change": change_text(case), "key": f"Faults:\n{faults}\n\nWrong claims:\n{wrong}", "review": text}
    # One pass, so that a marker inside the review is not itself replaced
    return re.sub(r"\{(change|key|review)\}", lambda m: parts[m[1]], read(HERE / "judge.txt"))


def squash(text):
    return re.sub(r"[\s*_`\\\"]+", " ", text).strip().lower()


def parse_grade(case, text, reply):
    """Return ({fault: verdict}, [(verdict, claim)], what a person must read)."""
    found = re.search(r"\{.*\}", reply, re.DOTALL)
    try:
        data = json.loads(found[0]) if found else {}
    except ValueError:
        data = {}
    verdicts, unsure = {}, []
    for fault in key(case)["faults"]:
        item = (data.get("faults") or {}).get(fault["id"]) or {}
        verdict, quote = item.get("verdict"), str(item.get("quote") or "")
        verdicts[fault["id"]] = verdict if verdict in ("found", "missed") else "unknown"
        if verdicts[fault["id"]] == "unknown" or any(squash(q) not in squash(text)
                                                     for q in re.split(r"\.\.\.|\u2026", quote)):
            unsure.append(fault["id"])
    others = [(o.get("verdict"), o.get("claim")) for o in data.get("others") or [] if isinstance(o, dict)]
    return verdicts, others, unsure if data else ["everything"]


def reference(case, quality):
    """A good review names every fault; a bad one names the first vaguely and makes a wrong claim."""
    data = key(case)
    if quality == "good":
        return "\n".join(f"{n}. {f['report']}" for n, f in enumerate(data["faults"], 1))
    name = data["faults"][0]["fixes"][0][0]
    return f"1. {data['decoys'][0]['claim']}\n2. {name} deserves a closer look.\nEverything else looks fine."


def outputs(stage, work):
    """Return [(name, case, arm, review)] for a stage."""
    if stage == "answers":
        return [(f"{c}.{q}", c, q, reference(c, q)) for c in FAULTY for q in ("good", "bad")]
    found = sorted((work / "runs" / stage).glob("*/review.txt"))
    return [(f.parent.name, *f.parent.name.split(".")[:2], read(f)) for f in found]


def grade(stage, work):
    out = work / "grades" / stage
    out.mkdir(parents=True, exist_ok=True)
    (work / "j").mkdir(exist_ok=True)

    def one(item):
        name, case, _, text = item
        if (out / f"{name}.json").exists() or not text.strip():
            return
        prompt = out / f"{name}.prompt"
        prompt.write_text(judge_prompt(case, text), encoding="utf-8")
        agent(["agy", "--prompt-file", prompt, "--out", out / name, "--fresh", work / "j", "--model", JUDGE,
               "--timeout", 300])
        if json.loads(read(out / name / "meta.json")).get("exit"):
            print("not graded, run grade again:", name)  # such as a usage limit
            return
        verdicts, others, unsure = parse_grade(case, text, read(out / name / "answer.txt"))
        (out / f"{name}.json").write_text(json.dumps({"verdicts": verdicts, "others": others, "read": unsure}),
                                          encoding="utf-8")

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, outputs(stage, work)))


def compare(rates, a, b):
    """Mean over the faulty cases of (b - a), with a one-sided 95% lower bound."""
    gaps = [statistics.mean(rates[c, b]) - statistics.mean(rates[c, a]) for c in FAULTY]
    return statistics.mean(gaps), statistics.mean(gaps) - T95 * statistics.stdev(gaps) / math.sqrt(len(gaps))


def finds_more(rates, a, b):
    mean, low = compare(rates, a, b)
    return mean >= GAIN and low > 0


def both_passes(rates, graded):
    """Count a fault as found by `single` if either pass of the same run number found it."""
    for (case, arm, n), verdicts in graded.items():
        other = graded.get((case, "single-2", n))
        if arm == "single-1" and other and verdicts:
            rates.setdefault((case, "single"), []).append(
                statistics.mean("found" in (verdicts[f], other[f]) for f in verdicts))


def report(stage, work):
    by_hand = work / "grades" / "by-hand.json"  # {"stage/name": {"H1": "found"}}
    fixed = json.loads(read(by_hand)) if by_hand.exists() else {}
    rates, graded, hits, extra, unread = {}, {}, {}, {}, []
    for name, case, arm, text in outputs(stage, work):
        file = work / "grades" / stage / f"{name}.json"
        if text.strip() and not file.exists():
            print("not graded:", name)
            continue
        data = json.loads(read(file)) if text.strip() else {
            "verdicts": {f["id"]: "missed" for f in key(case)["faults"]}, "others": [], "read": []}
        hand = fixed.get(f"{stage}/{name}", {})
        verdicts = {**data["verdicts"], **hand}
        unread += [f"{name} {f}" for f in data["read"] if f not in hand]
        kinds = [v for v, _ in data["others"]]
        if stage == "answers":
            want = {f["id"]: "found" if arm == "good" else "missed" for f in key(case)["faults"]}
            right = verdicts == want and kinds.count("wrong") == (0 if arm == "good" else 1)
            print(name, "as expected" if right else f"differs: {verdicts} {data['others']}")
            continue
        folder = work / "runs" / stage / name
        meta, log = json.loads(read(folder / "meta.json")), read(folder / "tools.jsonl")
        if meta.get("exit") or meta.get("timed_out") or not text.strip():
            print("failed run:", name)
        if ("SKILL.md" in log) != (arm[:3] in ("sin", "ens")):
            print("skill read or not read against its arm:", name)
        if read(folder / "diff.patch").strip() or read(folder / "commits.txt").strip():
            print("changed the repository:", name)
        agents = sum(json.loads(line)["name"] in ("Agent", "Task") for line in log.splitlines())
        if arm == "ensemble" and agents < 4:
            print("fewer than four subagents:", name, agents)
        graded[case, arm, name.split(".")[2]] = verdicts
        if verdicts:
            rates.setdefault((case, arm), []).append(statistics.mean(v == "found" for v in verdicts.values()))
        for f, v in verdicts.items():
            hits.setdefault((f, arm), []).append(v == "found")
        where = "fixed" if case in CLEAN else "faulty"
        extra.setdefault((arm, where), []).append((*(kinds.count(k) for k in ("real", "wrong", "minor")),
                                                   meta.get("cost_usd") or 0, meta.get("elapsed") or 0, agents))
    print("to read by hand:", unread or "none")
    if stage == "answers":
        return
    both_passes(rates, graded)
    arms = [a for a in ("plain", "builtin", "single-1", "single-2", "single", "ensemble") if (FAULTY[0], a) in rates]
    for case in FAULTY:
        print(case, *(f"{a} {statistics.mean(rates[case, a]):.2f}" for a in arms))
        for fault in key(case)["faults"]:
            print("  ", fault["id"], *(f"{a} {sum(hits[fault['id'], a])}/{len(hits[fault['id'], a])}"
                                      for a in arms if a != "single"))
    print("all", *(f"{a} {statistics.mean(statistics.mean(rates[c, a]) for c in FAULTY):.2f}" for a in arms))
    for (arm, where), rows in sorted(extra.items()):
        real, wrong, minor, cost, seconds, agents = (statistics.mean(x) for x in zip(*rows))
        print(f"{arm}, {where}: other claims {real:.1f} real, {wrong:.1f} wrong, {minor:.1f} minor; "
              f"USD {cost:.3f}, {seconds:.0f} s, {agents:.1f} subagents a run")
    if stage != "pilot":
        for a, b in (("plain", "builtin"), ("builtin", "single"), ("builtin", "ensemble"), ("single", "ensemble")):
            mean, low = compare(rates, a, b)
            print(f"{b} - {a}: {mean:+.3f}, lower bound {low:+.3f};", "more" if finds_more(rates, a, b) else "not more")


def proves(case, tree, fault):
    """Whether the proof of a fault passes on a tree. Any failure but an assertion is an error here."""
    env = {**os.environ, "PYTHONPATH": str(tree), "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([sys.executable, str(HERE / "cases" / case / "proofs.py"), fault], env=env, check=False,
                          capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert done.returncode == 0 or "AssertionError" in done.stderr, (case, fault, done.stderr)
    return done.returncode == 0


def check_case(case):
    """Show that the tests pass before and after the change, and that each fault is real and separate."""
    faults = key(case)["faults"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        trees = {"base": None, "change": [], "fixed": faults, **{f["id"]: [f] for f in faults}}
        for name, fixes in trees.items():
            tree = pathlib.Path(tmp) / name
            build(case, tree, changed=fixes is not None)
            fix(tree, fixes or [])
            done = subprocess.run([sys.executable, "-B", "-m", "unittest", "tests"], cwd=tree, check=False,
                                  capture_output=True, text=True, stdin=subprocess.DEVNULL)
            assert done.returncode == 0, (case, name, done.stderr)
            if fixes is not None:
                for f in faults:
                    assert proves(case, tree, f["id"]) == (f in fixes), (case, name, f["id"])
        repository(case, pathlib.Path(tmp) / "repository")
        size = git(pathlib.Path(tmp) / "repository", "diff", "--shortstat", "main").strip()
    return f"{case}: {len(faults)} faults, each real and separate; {size}"


def check():
    """Check the cases, the parsing and the arithmetic without starting an agent."""
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(check_case, FAULTY):
            print(line)
    assert sorted(p.name for p in (HERE / "cases").iterdir()) == sorted(FAULTY)
    ids = [f["id"] for c in FAULTY for f in key(c)["faults"]]
    assert len(ids) == len(set(ids)) == 18 and not key("ledger-fixed")["faults"]
    prompt = judge_prompt("rooms", reference("rooms", "good"))
    assert "+from repeat import monthly" in prompt and "Count only confirmed" in prompt and "fixes" not in prompt
    assert "no known fault" in judge_prompt("ledger-fixed", "fine")

    reply = {"faults": {"H1": {"verdict": "found", "quote": "the *fee* ... wrong"}, "H2": {"verdict": "missed"},
                        "H3": {"verdict": "found", "quote": "invented"}}, "others": [{"verdict": "wrong", "claim": "x"}]}
    verdicts, others, unsure = parse_grade("rooms", "The fee is wrong", f"```json\n{json.dumps(reply)}\n```")
    assert list(verdicts.values()) == ["found", "missed", "found"] and unsure == ["H3"] and others == [("wrong", "x")]
    assert parse_grade("rooms", "x", "no JSON")[2] == ["everything"]

    flat = {(c, a): [v] for c in FAULTY for a, v in (("builtin", 0.5), ("single", 0.55), ("ensemble", 0.8))}
    flat["rooms", "ensemble"], flat["flags", "ensemble"] = [0.7], [0.9]
    assert not finds_more(flat, "builtin", "single") and finds_more(flat, "builtin", "ensemble")
    rates = {}
    both_passes(rates, {("rooms", "single-1", "1"): {"H1": "found", "H2": "missed"},
                        ("rooms", "single-2", "1"): {"H1": "missed", "H2": "missed"}})
    assert rates == {("rooms", "single"): [0.5]}
    for stage, (model, runs, cases) in STAGES.items():
        print(stage, model, runs * len(cases) * len(ARMS), "runs")
    print("ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("action", choices=["check", "run", "grade", "report"])
    parser.add_argument("stage", nargs="?", choices=[*STAGES, "answers"])
    parser.add_argument("--work", type=pathlib.Path)
    parser.add_argument("--limit", type=float, help="stop starting runs once this many US dollars are spent")
    parser.add_argument("--cases", nargs="+", choices=FAULTY + CLEAN)
    a = parser.parse_args()
    if a.action == "check":
        return check()
    if not a.stage or not a.work:
        parser.error("this action needs a stage and --work")
    work = a.work.resolve()
    if work.is_relative_to(pathlib.Path.home()) or work.is_relative_to(HERE.parents[2]):
        parser.error("--work must be outside the home directory and the repository")
    work.mkdir(parents=True, exist_ok=True)
    if a.action == "run":
        if a.stage == "answers" or a.limit is None:
            parser.error("run needs a stage with runs, and --limit")
        return run(a.stage, work, a.limit, a.cases or STAGES[a.stage][2])
    return (grade if a.action == "grade" else report)(a.stage, work)


if __name__ == "__main__":
    main()
