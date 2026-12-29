"""Run, grade and report the refining-backlog-items evaluation described in README.md.

    python evaluate.py check                       # free: needs no agent
    python evaluate.py run STAGE --work DIR --limit USD
    python evaluate.py grade STAGE --work DIR      # STAGE "answers" grades the reference answers
    python evaluate.py report STAGE --work DIR

DIR is outside the repository and outside the home directory. Every run and grade is a paid session.
"""

import argparse
import json
import math
import pathlib
import random
import re
import shutil
import statistics
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = HERE.parents[2] / "skills"
RUNNER = SKILLS / "running-agent-clis" / "scripts" / "run_agent.py"
CASES = ["address-change", "pause-api", "planning-notes", "export-review"]
STAGES = {  # model, runs per case in each arm
    "pilot": ("claude-haiku-5-5", {"none": 1, "current": 1, "shorter": 1}),
    "main": ("claude-haiku-5-5", {"none": 6, "current": 12, "shorter": 12}),
    "confirm": ("claude-sonnet-5-6", {"current": 3, "shorter": 3}),
}
JUDGE = "gemini-4-neon-medium"
GUIDE = "Read guide/SKILL.md first and follow it.\n\n"
CHECK = re.compile(r"^- \*\*([A-D]\d+)\*\*( \(critical\))?:", re.M)
MARGIN = 0.05  # the largest fall in the mean score that counts as "no worse"
CRITICAL_FALL = 4  # of 12 runs


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def checks(case):
    """Return {identifier: critical} from a key."""
    return {m[1]: bool(m[2]) for m in CHECK.finditer(read(HERE / "keys" / f"{case}.md"))}


def bad_fails(case):
    line = read(HERE / "keys" / f"{case}.md").split("The bad reference answer fails", 1)[1]
    return set(re.findall(r"[A-D]\d+", line))


def source(case):
    files = sorted((HERE / "fixtures" / case).rglob("*.md"))
    return "\n\n".join(f"File {f.name}:\n{read(f)}" for f in files)


def judge_prompt(case, answer):
    key = read(HERE / "keys" / f"{case}.md").split("The bad reference answer fails", 1)[0]
    task = read(HERE / "prompts" / f"{case}.txt")
    parts = {"source": f"Request: {task}\n{source(case)}", "key": key, "answer": answer}
    # One pass, so that a marker inside the answer is not itself replaced
    return re.sub(r"\{(source|key|answer)\}", lambda m: parts[m[1]], read(HERE / "judge.txt"))


def squash(text):
    return re.sub(r"[\s*_`]+", " ", text).strip().lower()


def parse_grade(case, answer, reply):
    """Return ({identifier: verdict}, identifiers a person must read)."""
    found = re.search(r"\{.*\}", reply, re.S)
    try:
        data = json.loads(found[0]) if found else {}
    except ValueError:
        data = {}
    verdicts, unsure = {}, []
    for c in checks(case):
        item = data.get(c) if isinstance(data.get(c), dict) else {}
        verdict, quote = item.get("verdict"), str(item.get("quote") or "")
        verdicts[c] = verdict if verdict in ("pass", "fail") else "unknown"
        if verdicts[c] == "unknown" or (quote and squash(quote) not in squash(answer)):
            unsure.append(c)
    return verdicts, unsure


def new_numbers(case, answer):
    """Numbers in the answer that the source lacks: runs to read, not a score."""
    def numbers(text):
        return set(re.findall(r"(?<![\w.-])\d[\d,:.]*\d|(?<![\w.-])\d\b", text))
    return sorted(n for n in numbers(answer) - numbers(source(case)) if not re.fullmatch(r"\d", n))


def seed(work, case, arm):
    path = work / "seeds" / f"{case}-{arm}"
    if path.exists():
        return path
    shutil.copytree(HERE / "fixtures" / case, path)
    if arm == "current":
        shutil.copytree(SKILLS / "refining-backlog-items", path / "guide")
    elif arm == "shorter":
        (path / "guide").mkdir()
        shutil.copy(HERE / "shorter-skill.md", path / "guide" / "SKILL.md")
    return path


def agent(args):
    subprocess.run([sys.executable, str(RUNNER), *map(str, args)], capture_output=True,
                   stdin=subprocess.DEVNULL, check=False)


def run(stage, work, limit):
    model, arms = STAGES[stage]
    out, spent, lock = work / "runs" / stage, [0.0], threading.Lock()
    (work / "w").mkdir(parents=True, exist_ok=True)
    (work / "prompts").mkdir(exist_ok=True)
    jobs = []
    for case in CASES:
        for arm in arms:
            text = read(HERE / "prompts" / f"{case}.txt")
            name = work / "prompts" / f"{case}-{arm}.txt"
            name.write_text(text if arm == "none" else GUIDE + text, encoding="utf-8")
            seed(work, case, arm)
    for n in range(1, max(arms.values()) + 1):
        block = [(c, a, n) for c in CASES for a, runs in arms.items() if n <= runs]
        random.Random(n).shuffle(block)
        jobs += block

    def one(job):
        case, arm, n = job
        dest = out / f"{case}.{arm}.{n}"
        if (dest / "meta.json").exists():
            return
        with lock:
            if spent[0] >= limit:
                return
        agent(["claude", "--prompt-file", work / "prompts" / f"{case}-{arm}.txt", "--out", dest,
               "--fresh", work / "w", "--seed", seed(work, case, arm), "--model", model,
               "--timeout", 600, "--allow", "Read(./**)", "--extra=--disallowedTools",
               "--extra=Agent,ListAgents,SendMessage", "--extra=--max-budget-usd", "--extra=1"])
        with lock:
            spent[0] += json.loads(read(dest / "meta.json")).get("cost_usd") or 0

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, jobs))
    done = len(list(out.glob("*/meta.json")))
    print(f"{stage}: {done} of {len(jobs)} runs; spent USD {spent[0]:.2f}")


def outputs(stage, work):
    """Return [(name, case, arm, answer file)] for a stage."""
    if stage == "answers":
        return [(f"{c}.{q}", c, q, HERE / "answers" / f"{c}-{q}.txt")
                for c in CASES for q in ("good", "bad")]
    found = sorted((work / "runs" / stage).glob("*/answer.txt"))
    return [(f.parent.name, *f.parent.name.split(".")[:2], f) for f in found]


def grade(stage, work):
    out = work / "grades" / stage
    out.mkdir(parents=True, exist_ok=True)
    (work / "w").mkdir(parents=True, exist_ok=True)

    def one(item):
        name, case, _, file = item
        if (out / f"{name}.json").exists() or not read(file).strip():
            return
        prompt = out / f"{name}.prompt"
        prompt.write_text(judge_prompt(case, read(file)), encoding="utf-8")
        agent(["agy", "--prompt-file", prompt, "--out", out / name, "--fresh", work / "w",
               "--model", JUDGE, "--timeout", 300])
        verdicts, unsure = parse_grade(case, read(file), read(out / name / "answer.txt"))
        used = len(read(out / name / "tools.jsonl").splitlines())
        (out / f"{name}.json").write_text(
            json.dumps({"verdicts": verdicts, "read": unsure, "tools": used}), encoding="utf-8")

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, outputs(stage, work)))


def score(verdicts):
    return sum(v == "pass" for v in verdicts.values()) / len(verdicts)


def compare(cells, a, b):
    """Mean over cases of (b - a), with a one-sided 95% lower bound."""
    diff = variance = 0.0
    for case in CASES:
        x, y = cells[case, a], cells[case, b]
        diff += (statistics.mean(y) - statistics.mean(x)) / len(CASES)
        variance += (statistics.variance(x) / len(x) + statistics.variance(y) / len(y)) / 16
    return diff, diff - 1.66 * math.sqrt(variance)


def report(stage, work):
    by_hand = work / "grades" / "by-hand.json"  # {"stage/name": {"A1": "pass"}}
    fixed = json.loads(read(by_hand)) if by_hand.exists() else {}
    cells, passed, count, unread = {}, {}, {}, []
    for name, case, arm, file in outputs(stage, work):
        grade_file = work / "grades" / stage / f"{name}.json"
        if not read(file).strip():
            verdicts = dict.fromkeys(checks(case), "fail")  # an empty answer has failed
        else:
            data = json.loads(read(grade_file))
            hand = fixed.get(f"{stage}/{name}", {})
            verdicts = {**data["verdicts"], **hand}
            unread += [f"{name} {c}" for c in data["read"] if c not in hand]
        cells.setdefault((case, arm), []).append(score(verdicts))
        for c, v in verdicts.items():
            passed[c, arm] = passed.get((c, arm), 0) + (v == "pass")
            count[c, arm] = count.get((c, arm), 0) + 1
        if stage == "answers":
            fails = {c for c, v in verdicts.items() if v != "pass"}
            want = bad_fails(case) if arm == "bad" else set()
            print(name, "as expected" if fails == want else f"differs: {sorted(fails ^ want)}")
        else:
            meta = json.loads(read(file.parent / "meta.json"))
            log = read(file.parent / "tools.jsonl")
            if meta.get("exit") or meta.get("timed_out"):
                print("failed run:", name)
            if ("guide" in log and "SKILL.md" in log) != (arm != "none"):
                print("guide read or not read against its arm:", name)
            if new_numbers(case, read(file)):
                                print("numbers to read:", name, new_numbers(case, read(file)))
            if read(file).strip() and json.loads(read(grade_file))["tools"]:
                print("judge used tools:", name)
    print("still to read by hand:", unread or "none")
    if stage == "answers":
        return
    arms = [a for a in ("none", "current", "shorter") if (CASES[0], a) in cells]
    for case in CASES:
        print(case, *(f"{a} {statistics.mean(cells[case, a]):.2f}" for a in arms))
        for c, critical in checks(case).items():
            print(f"  {c}{'*' if critical else ''}",
                  *(f"{a} {passed[c, a]}/{count[c, a]}" for a in arms))
    if stage == "pilot":
        return
    diff, low = compare(cells, "current", "shorter")
    print(f"shorter - current: {diff:+.3f}, lower bound {low:+.3f}")
    fell = [c for case in CASES for c, critical in checks(case).items() if critical
            and passed[c, "current"] - passed[c, "shorter"] >=
            (CRITICAL_FALL if stage == "main" else 3)]
    limit = low > -MARGIN if stage == "main" else diff > -2 * MARGIN
    print("critical checks that fell:", fell or "none")
    print("decision:", "no worse" if limit and not fell else "not shown to be no worse")
    if stage == "main":
        gain, gain_low = compare(cells, "none", "current")
        print(f"current - none: {gain:+.3f}, lower bound {gain_low:+.3f}")
        gain, gain_low = compare(cells, "none", "shorter")
        print(f"shorter - none: {gain:+.3f}, lower bound {gain_low:+.3f}")


def check():
    """Check the cases, the parsing and the arithmetic without starting an agent."""
    for case in CASES:
        known, fails = checks(case), bad_fails(case)
        assert len(known) >= 6 and any(known.values()) and fails <= set(known), case
        for quality in ("good", "bad"):
            answer = read(HERE / "answers" / f"{case}-{quality}.txt")
            text = judge_prompt(case, answer)
            assert answer in text and "bad reference" not in text, case
            print(case, quality, "new numbers:", new_numbers(case, answer))
        print(case, len(known), "checks,", sum(known.values()), "critical, bad fails", len(fails))
    first = {c: {"verdict": "pass", "quote": "Correct the  address", "reason": ""}
             for c in checks("address-change")}
    first["A2"] = {"verdict": "pass", "quote": "not in the answer", "reason": ""}
    del first["A3"]
    verdicts, unsure = parse_grade("address-change", "**Correct** the address",
                                   f"```json\n{json.dumps(first)}\n```")
    assert unsure == ["A2", "A3"] and verdicts["A3"] == "unknown" and verdicts["A1"] == "pass"
    assert parse_grade("address-change", "x", "no JSON")[0]["A1"] == "unknown"
    same = {(c, a): [0.7, 0.8, 0.9] * 4 for c in CASES for a in ("current", "shorter")}
    assert compare(same, "current", "shorter")[1] > -MARGIN
    worse = {k: [v - 0.1 for v in x] if k[1] == "shorter" else x for k, x in same.items()}
    assert compare(worse, "current", "shorter")[1] < -MARGIN
    for stage, (model, arms) in STAGES.items():
        print(stage, model, sum(arms.values()) * len(CASES), "runs")
    print("ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", maxsplit=1)[0])
    parser.add_argument("action", choices=["check", "run", "grade", "report"])
    parser.add_argument("stage", nargs="?", choices=[*STAGES, "answers"])
    parser.add_argument("--work", type=pathlib.Path)
    parser.add_argument("--limit", type=float)
    a = parser.parse_args()
    if a.action == "check":
        check()
        return
    if not a.stage or not a.work:
        parser.error("STAGE and --work are needed")
    if a.action == "run":
        if a.limit is None or a.stage == "answers":
            parser.error("run needs --limit and a stage other than answers")
        run(a.stage, a.work.resolve(), a.limit)
    elif a.action == "grade":
        grade(a.stage, a.work.resolve())
    else:
        report(a.stage, a.work.resolve())


if __name__ == "__main__":
    main()
