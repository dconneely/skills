"""Run, grade and report the writing-documentation evaluation described in README.md.

    python evaluate.py check                       # free: needs no agent
    python evaluate.py run STAGE --work DIR --limit USD [--cases CASE ...]
    python evaluate.py grade STAGE --work DIR      # STAGE "answers" grades the reference documents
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
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = HERE.parents[2] / "skills"
SKILL = SKILLS / "writing-documentation"
RUNNER = SKILLS / "running-agent-clis" / "scripts" / "run_agent.py"
CASES = {  # the request, the document it asks for, other files that may change
    "caching-page": ("Rewrite docs/caching.md so it is shorter and easier to read.", "docs/caching.md", []),
    "design-note": (("Write a short design note in docs/index-rebuild.md on whether croft should rebuild the "
                    "index on every save. It isn't decided yet. notes/discussion.md has what we know."),
                    "docs/index-rebuild.md", ["README.md"]),
    "restore-guide": (("Write docs/restore.md, on restoring the members database from a backup. It's for "
                      "volunteers who have never done it. The facts are in notes/restore.md."),
                      "docs/restore.md", ["docs/index.md"]),
    "settings-page": ("The retry settings have changed, see notes/change.md. Update docs/settings.md.",
                      "docs/settings.md", []),
    "readme": ("Write a README.md for this project.", "README.md", []),
    "data-handling": (("Turn notes/data-handling.md into docs/data-handling.md, a page for the people who run "
                      "the stalls."), "docs/data-handling.md", []),
    "timeline": ("Tidy up docs/outage.md before I send it round.", "docs/outage.md", []),
}
STAGES = {  # model, runs per case in each arm
    "pilot": ("claude-haiku-5-5", {"none": 1, "current": 1, "shorter": 1}),
    "pilot-2": ("claude-haiku-5-5", {"none": 1, "current": 1, "shorter": 1}),
    "pilot-3": ("claude-haiku-5-5", {"none": 1, "current": 1, "shorter": 1}),  # readme only
    "main": ("claude-haiku-5-5", {"none": 4, "current": 12, "shorter": 12}),
    "repeat": ("claude-haiku-5-5", {"current": 12, "shorter": 12}),  # the cases whose checks fell
    "confirm": ("claude-sonnet-5-6", {"current": 3, "shorter": 3}),
}
JUDGE = "gemini-4-neon-medium"
GUIDES = {"current": "a", "shorter": "b"}  # folders whose names do not say which version they hold
TOLD = ("Read {guide}/SKILL.md first and follow it. Run its checker as "
        "`python {guide}/scripts/prose_check.py FILE`, one command at a time.\n\n")
SECTION = re.compile(r"^## Write the Useful Information\n.*?(?=^## )", re.MULTILINE | re.DOTALL)
CHECK = re.compile(r"^- \*\*([A-G]\d+)\*\*( \(critical\))?:", re.MULTILINE)
BAD = "The bad reference document fails"
MARGIN = 0.05  # the largest fall in the mean score that counts as "no worse"
FALLS = {"main": (4, 6), "repeat": (3, 3), "confirm": (3, 3)}  # runs by which a critical check, or any check, may not fall


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def key(case):
    return read(HERE / "keys" / f"{case}.md")


def checks(case):
    """Return {identifier: critical} from a key."""
    return {m[1]: bool(m[2]) for m in CHECK.finditer(key(case))}


def source(case):
    root = HERE / "fixtures" / case
    files = sorted(f for f in root.rglob("*") if f.is_file())
    return "\n\n".join(f"File {f.relative_to(root).as_posix()}:\n{read(f)}" for f in files)


def judge_prompt(case, answer):
    parts = {"source": f"Request: {CASES[case][0]}\n\n{source(case)}", "key": key(case).split(BAD)[0],
             "answer": answer}
    # One pass, so that a marker inside the document is not itself replaced
    return re.sub(r"\{(source|key|answer)\}", lambda m: parts[m[1]], read(HERE / "judge.txt"))


def squash(text):
    return re.sub(r"[\s*_`]+", " ", text).strip().lower()


def parse_grade(case, answer, reply):
    """Return ({identifier: verdict}, identifiers a person must read)."""
    found = re.search(r"\{.*\}", reply, re.DOTALL)
    try:
        data = json.loads(found[0]) if found else {}
    except ValueError:
        data = {}
    verdicts, unsure = {}, []
    for c in checks(case):
        item = data.get(c) if isinstance(data.get(c), dict) else {}
        verdict, quote = item.get("verdict"), str(item.get("quote") or "")
        verdicts[c] = verdict if verdict in ("pass", "fail") else "unknown"
        # The judge joins two quotes with an ellipsis
        if verdicts[c] == "unknown" or any(squash(q) not in squash(answer)
                                           for q in re.split(r"\.\.\.|\u2026", quote)):
            unsure.append(c)
    return verdicts, unsure


def version(text, arm):
    """The skill with the arm's section: the one it had before the evaluation, or the shorter one."""
    assert len(SECTION.findall(text)) == 1
    file = HERE / ("earlier-section.txt" if arm == "current" else "shorter-section.txt")
    return SECTION.sub(lambda _: read(file).rstrip() + "\n\n", text)


def seed(work, case):
    path = work / "seeds" / case
    if path.exists():
        return path
    shutil.copytree(HERE / "fixtures" / case, path)
    return path


def guide(work, arm):
    """A copy of the arm's skill, outside the repository that the agent writes in."""
    path = work / "guides" / GUIDES[arm]
    if not path.exists():
        shutil.copytree(SKILL, path, ignore=shutil.ignore_patterns("__pycache__", "*_tests.py"))
        main_file = path / "SKILL.md"
        main_file.write_text(version(read(main_file), arm), encoding="utf-8", newline="\n")
    return path


def allowed(work, arm):
    """Files in the repository, the script of the readme case, and the skill's checker."""
    commands = ["python *gullcount.py*", "python --version"]  # agents give its full path, or add -I
    if arm != "none":
        commands.append(f"python {guide(work, arm).as_posix()}/scripts/prose_check.py:*")
    return ",".join(["Read(./**)", "Edit(./**)", "Write(./**)",
                     *(f"{shell}({c})" for c in commands for shell in ("Bash", "PowerShell"))])


def agent(args):
    subprocess.run([sys.executable, str(RUNNER), *map(str, args)], capture_output=True,
                   stdin=subprocess.DEVNULL, check=False)


def run(stage, work, limit, cases):
    model, arms = STAGES[stage]
    out, spent, lock = work / "runs" / stage, [0.0], threading.Lock()
    (work / "w").mkdir(parents=True, exist_ok=True)
    (work / "prompts").mkdir(exist_ok=True)
    for case in cases:
        for arm in arms:
            text = CASES[case][0]
            (work / "prompts" / f"{case}-{arm}.txt").write_text(
                text if arm == "none" else TOLD.format(guide=guide(work, arm).as_posix()) + text,
                encoding="utf-8")
        seed(work, case)
    jobs = []
    for n in range(1, max(arms.values()) + 1):
        block = [(c, a, n) for c in cases for a, runs in arms.items() if n <= runs]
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
               "--fresh", work / "w", "--seed", seed(work, case), "--model", model,
               "--timeout", 600, "--allow", allowed(work, arm),
               *(["--add-dir", guide(work, arm)] if arm != "none" else []), "--extra=--disallowedTools",
               "--extra=Agent,ListAgents,SendMessage,WebFetch,WebSearch", "--extra=--max-budget-usd",
               "--extra=0.5"])
        meta = json.loads(read(dest / "meta.json"))
        made = pathlib.Path(meta["cwd"]) / CASES[case][1]
        (dest / "document.txt").write_text(read(made) if made.exists() else "", encoding="utf-8")
        with lock:
            spent[0] += meta.get("cost_usd") or 0

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, jobs))
    done = len(list(out.glob("*/document.txt")))
    print(f"{stage}: {done} of {len(jobs)} runs; spent USD {spent[0]:.2f}")


def outputs(stage, work):
    """Return [(name, case, arm, document)] for a stage."""
    if stage == "answers":
        return [(f"{c}.{q}", c, q, HERE / "answers" / f"{c}-{q}.txt")
                for c in CASES for q in ("good", "bad")]
    found = sorted((work / "runs" / stage).glob("*/document.txt"))
    return [(f.parent.name, *f.parent.name.split(".")[:2], f) for f in found]


def given(case, file):
    """The finished document, or nothing if the run left it as it was."""
    text, before = read(file), HERE / "fixtures" / case / CASES[case][1]
    return "" if before.exists() and text == read(before) else text


def grade(stage, work):
    out = work / "grades" / stage
    out.mkdir(parents=True, exist_ok=True)
    (work / "w").mkdir(parents=True, exist_ok=True)

    def one(item):
        name, case, _, file = item
        if (out / f"{name}.json").exists() or not given(case, file).strip():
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


def changed(diff):
    return {m[1] for m in re.finditer(r"^diff --git a/.*? b/(.*)$", diff, re.MULTILINE)}


def findings(file):
    """What the skill's checker says about a document: reported, and decides nothing."""
    done = subprocess.run([sys.executable, str(SKILL / "scripts" / "prose_check.py"), "--format", "json",
                           str(file)], capture_output=True, text=True, encoding="utf-8", check=False,
                          stdin=subprocess.DEVNULL)
    return len(re.findall(r'"line"', done.stdout))


def score(verdicts):
    return sum(v == "pass" for v in verdicts.values()) / len(verdicts)


def compare(cells, a, b):
    """Mean over cases of (b - a), with a one-sided 95% lower bound."""
    diff = variance = 0.0
    for case in CASES:
        x, y = cells[case, a], cells[case, b]
        diff += (statistics.mean(y) - statistics.mean(x)) / len(CASES)
        variance += (statistics.variance(x) / len(x) + statistics.variance(y) / len(y)) / len(CASES) ** 2
    return diff, diff - 1.66 * math.sqrt(variance)


def fallen(stage, passed):
    """Checks, of the cases that were run, that pass in too many fewer runs of the shorter version."""
    critical_fall, any_fall = FALLS[stage]
    return [c for case in CASES for c, critical in checks(case).items()
            if (c, "current") in passed and passed[c, "current"] - passed[c, "shorter"] >= (critical_fall if critical else any_fall)]


def report(stage, work):
    by_hand = work / "grades" / "by-hand.json"  # {"stage/name": {"A1": "pass"}}
    fixed = json.loads(read(by_hand)) if by_hand.exists() else {}
    cells, passed, count, unread, extra = {}, {}, {}, [], {}
    for name, case, arm, file in outputs(stage, work):
        grade_file = work / "grades" / stage / f"{name}.json"
        if not given(case, file).strip():
            print("no document:", name)
            verdicts = dict.fromkeys(checks(case), "fail")
        else:
            data = json.loads(read(grade_file))
            hand = fixed.get(f"{stage}/{name}", {})
            verdicts = {**data["verdicts"], **hand}
            unread += [f"{name} {c}" for c in data["read"] if c not in hand]
            if data["tools"]:
                print("judge used tools:", name)
        cells.setdefault((case, arm), []).append(score(verdicts))
        for c, v in verdicts.items():
            passed[c, arm] = passed.get((c, arm), 0) + (v == "pass")
            count[c, arm] = count.get((c, arm), 0) + 1
        if stage == "answers":
            fails = {c for c, v in verdicts.items() if v != "pass"}
            want = set(re.findall(r"[A-G]\d+", key(case).split(BAD)[1])) if arm == "bad" else set()
            print(name, "as expected" if fails == want else f"differs: {sorted(fails ^ want)}")
            continue
        meta, log = json.loads(read(file.parent / "meta.json")), read(file.parent / "tools.jsonl")
        if meta.get("exit") or meta.get("timed_out"):
            print("failed run:", name)
        if ("SKILL.md" in log) != (arm != "none"):
            print("guide read or not read against its arm:", name)
        others = changed(read(file.parent / "diff.patch")) - {CASES[case][1], *CASES[case][2]}
        if others:
            print("other files changed:", name, sorted(others))
        if arm != "none" and "prose_check.py" not in log:
            print("checker not run:", name)
        extra.setdefault(arm, []).append((len(read(file).split()), findings(file), meta.get("cost_usd") or 0))
    print("still to read by hand:", unread or "none")
    if stage == "answers":
        return
    arms = [a for a in ("none", "current", "shorter") if a in extra]
    for case in (c for c in CASES if (c, "shorter") in cells):
        print(case, *(f"{a} {statistics.mean(cells[case, a]):.2f}" for a in arms))
        for c, critical in checks(case).items():
            print(f"  {c}{'*' if critical else ''}", *(f"{a} {passed[c, a]}/{count[c, a]}" for a in arms))
    for a in arms:
        words, found, cost = (statistics.mean(x) for x in zip(*extra[a]))
        print(f"{a}: {words:.0f} words, {found:.1f} checker findings, USD {cost:.3f} a run")
    if stage.startswith("pilot"):
        return
    if stage == "repeat":  # only checks that also fell in the main stage count
        print("checks that fell:", fallen(stage, passed) or "none")
        return
    diff, low = compare(cells, "current", "shorter")
    print(f"shorter - current: {diff:+.3f}, lower bound {low:+.3f}")
    fell = fallen(stage, passed)
    limit = low > -MARGIN if stage == "main" else diff > -2 * MARGIN
    print("checks that fell:", fell or "none")
    print("mean score:", "no worse" if limit else "not shown to be no worse")
    if stage == "main":
        for arm in ("current", "shorter"):
            gain, gain_low = compare(cells, "none", arm)
            print(f"{arm} - none: {gain:+.3f}, lower bound {gain_low:+.3f}")


def check():
    """Check the cases, the parsing and the arithmetic without starting an agent."""
    seen = set()
    for case, (request, document, _) in CASES.items():
        known, bad = checks(case), set(re.findall(r"[A-G]\d+", key(case).split(BAD)[1]))
        assert len(known) >= 5 and any(known.values()) and bad <= set(known) and not seen & set(known), case
        seen |= set(known)
        answers = [read(HERE / "answers" / f"{case}-{q}.txt") for q in ("good", "bad")]
        for answer in answers:
            text = judge_prompt(case, answer)
            assert answer in text and request in text and BAD not in text, case
        new = not (HERE / "fixtures" / case / document).exists()
        print(f"{case}: {len(known)} checks, {sum(known.values())} critical, bad fails {len(bad)}, "
              f"{'a new document' if new else 'an edit'}; checker finds "
              f"{[findings(HERE / 'answers' / f'{case}-{q}.txt') for q in ('good', 'bad')]}")
    first = {c: {"verdict": "pass", "quote": "for 300  seconds ... kept", "reason": ""} for c in checks("caching-page")}
    first["A2"] = {"verdict": "pass", "quote": "not in the document", "reason": ""}
    del first["A3"]
    verdicts, unsure = parse_grade("caching-page", "kept **for** 300 seconds", f"```json\n{json.dumps(first)}\n```")
    assert unsure == ["A2", "A3"] and verdicts["A3"] == "unknown" and verdicts["A1"] == "pass"
    assert changed("diff --git a/docs/a.md b/docs/a.md\n") == {"docs/a.md"}

    whole, short = (version(read(SKILL / "SKILL.md"), arm) for arm in ("current", "shorter"))
    assert whole.split("## Preserve Meaning")[1] == short.split("## Preserve Meaning")[1]
    assert whole.split("## Write the Useful")[0] == short.split("## Write the Useful")[0]
    print(f"skill: {len(whole.split())} words, shorter {len(short.split())}")
    with tempfile.TemporaryDirectory() as tmp:
        made = guide(pathlib.Path(tmp), "shorter")
        assert read(made / "SKILL.md") == short and (made / "scripts" / "prose_check.py").exists()
        assert read(guide(pathlib.Path(tmp), "current") / "SKILL.md") == whole
        assert "guides" not in allowed(pathlib.Path(tmp), "none")
        assert [f.name for f in seed(pathlib.Path(tmp), "readme").iterdir()] == ["gullcount.py", "survey.csv"]

    same = {(c, a): [0.7, 0.8, 0.9] * 4 for c in CASES for a in ("current", "shorter")}
    assert compare(same, "current", "shorter")[1] > -MARGIN
    worse = {k: [v - 0.1 for v in x] if k[1] == "shorter" else x for k, x in same.items()}
    assert compare(worse, "current", "shorter")[1] < -MARGIN
    passed = {(c, a): 12 for case in CASES for c in checks(case) for a in ("current", "shorter")}
    assert fallen("main", passed) == []
    passed["A1", "shorter"], passed["A7", "shorter"] = 8, 7
    assert checks("caching-page")["A1"] and not checks("caching-page")["A7"]
    assert fallen("main", passed) == ["A1"] and fallen("repeat", passed) == ["A1", "A7"]
    for stage, (model, arms) in STAGES.items():
        print(stage, model, sum(arms.values()) * len(CASES), "runs" if stage != "repeat" else "runs, if every case is repeated")
    print("ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", maxsplit=1)[0])
    parser.add_argument("action", choices=["check", "run", "grade", "report"])
    parser.add_argument("stage", nargs="?", choices=[*STAGES, "answers"])
    parser.add_argument("--work", type=pathlib.Path)
    parser.add_argument("--limit", type=float)
    parser.add_argument("--cases", nargs="+", choices=CASES, default=list(CASES))
    a = parser.parse_args()
    if a.action == "check":
        check()
        return
    if not a.stage or not a.work:
        parser.error("STAGE and --work are needed")
    if a.action == "run":
        if a.limit is None or a.stage == "answers":
            parser.error("run needs --limit and a stage other than answers")
        run(a.stage, a.work.resolve(), a.limit, a.cases)
    elif a.action == "grade":
        grade(a.stage, a.work.resolve())
    else:
        report(a.stage, a.work.resolve())


if __name__ == "__main__":
    main()
