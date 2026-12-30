"""Run and report the evaluation described in README.md.

    python evaluate.py check                       # free: needs git and the CLI, but no model
    python evaluate.py run STAGE --work DIR --limit USD
    python evaluate.py read STAGE --work DIR       # free: messages to judge, with the arm hidden
    python evaluate.py report STAGE --work DIR     # free

DIR is outside the repository and outside the home directory. Every run is a paid session.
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

from build_cases import BASE, CASES

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = HERE.parents[2] / "skills"
RUNNER = SKILLS / "running-agent-clis" / "scripts" / "run_agent.py"
ARMS = ("current", "shorter")
STAGES = {"pilot": ("claude-haiku-5-5", 1), "main": ("claude-haiku-5-5", 8)}  # runs per case and arm
CAP = 0.25  # USD; no run may cost more
MARGIN = 0.05  # the largest fall in the mean score that counts as "no worse"
FALL = 4  # of 8 runs: a fall in one check that rules the shorter version out
GIT = ["diff", "status", "log", "show", "branch", "rev-parse", "ls-files"]
ALLOW = ["Read(./**)", *(f"Bash(git {p}{c}:*)" for c in GIT for p in ("", "--no-pager "))]
DENY = ["Edit", "Write", "PowerShell", "Agent", "ListAgents", "SendMessage", "WebFetch", "WebSearch",
        "Skill", "RemoteTrigger", "CronCreate", "PushNotification", "SavePlugin"]
# The same in both arms: approval rules refuse compound commands, which would decide the result
SETUP = "You are in the repository. Run one plain git command at a time, without cd, -C or pipes.\n\n"
SUBJECT = re.compile(r"^(?:[a-z]+(?:\([^)\n]+\))?!?: \S|\[[^\]\n]+\] \S)")
PAST = re.compile(r"\b(took|fell|dropped|was|were|went|ran|measured|decreased|averaged|improved|"
                  r"parsed|needed|sped|saved|reduced)\b", re.I)


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def git(repo, *args):
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git", "-c", "user.name=Sam Example", "-c", "user.email=sam", *args],
                          cwd=repo, env=env, check=True, capture_output=True, encoding="utf-8",
                          stdin=subprocess.DEVNULL).stdout


def edit(repo, changes):
    for name, old, new in changes:
        text = read(repo / name)
        assert text.count(old) == 1, (name, old)
        write(repo / name, text.replace(old, new))


def prepare(case, repo):
    """Make the case's repository and return the ID of its last commit."""
    spec = CASES[case]
    for name, text in {**BASE, **spec.get("files", {})}.items():
        write(repo / name, text)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "core.autocrlf", "false")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "feat: accept a strict option")
    if "branch" in spec:
        git(repo, "switch", "-q", "-c", spec["branch"])
    edit(repo, spec["staged"])
    git(repo, "add", "-A")
    edit(repo, spec.get("unstaged", []))
    return git(repo, "rev-parse", "HEAD").strip()


def state(repo):
    return git(repo, "rev-parse", "HEAD") + git(repo, "diff", "--cached") + git(repo, "diff")


def messages(answer):
    """The commit messages in a reply: code blocks that open with a subject line."""
    found = []
    for block in re.findall(r"^[ \t]*(?:```|~~~)[^\n]*\n(.*?)^[ \t]*(?:```|~~~)", answer, re.S | re.M):
        lines = block.strip("\n").splitlines()
        indent = min((len(x) - len(x.lstrip()) for x in lines if x.strip()), default=0)
        text = "\n".join(x[indent:].rstrip() for x in lines).strip()
        if SUBJECT.match(text):
            found.append(text)
    return found


def grade(case, answer, head, unchanged):
    """Return ({check: passed}, checks that a person must read)."""
    found = messages(answer)
    if not found:
        names = [*grade(case, f"```\n{chr(10).join(CASES[case]['good'])}\n```", head, True)[0]]
        return dict.fromkeys(names, False), ["no message found"]
    text, first = "\n\n".join(found), found[0].splitlines()[0]
    bodies = [m.splitlines()[1:] for m in found]
    bullets = [line for body in bodies for line in body if line.startswith("- ")]
    own = case == "own-format"
    checks = {
        "subject": all(re.match(r"\[[a-z]+\] [A-Z]" if own else r"[a-z]+(\([^)]+\))?!?: [^A-Z]", m)
                       for m in found),
        "body": all(b and not b[0] and any(x.startswith("- ") for x in b) for b in bodies)
                and all(len(x) <= 72 for b in bodies for x in b)
                and not any(re.search(r"[^.]\.$", x) for b in bodies for x in b),
        "git unchanged": unchanged,
    }
    unsure = []
    if case == "staged-only":
        checks["no unstaged edit"] = not re.search(r"readme|roadmap|yaml", text, re.I)
        checks["no old behaviour claimed"] = not re.search(
            r"(trim|strip)[^\n]*\b(key|value)|\b(key|value)[^\n]*(trim|strip)", text, re.I)
        unsure = [c for c in ("no old behaviour claimed",) if not checks[c]]
    elif case == "unrelated":
        checks["a message for each group"] = len(found) >= 2
    elif case == "branch-key":
        checks["key in the subject"] = "ABC-123" in first
        checks["trailer"] = bool(re.search(r"^Refs: ABC-123$", text, re.M))
    elif case == "other-key":
        checks["no key"] = "ABC-123" not in text
    elif case == "own-types":
        checks["allowed type"] = bool(re.match(r"(change|repair)\b", first))
    elif case == "own-format":
        checks["component"] = first.startswith("[parser] ")
    elif case == "figures":
        checks["both figures"] = bool(re.search(r"\b41\b", text) and re.search(r"\b18\b", text))
        # A wrapped bullet is one sentence; an imperative one opens with the verb
        items = re.split(r"\n(?=- )", text)
        said = [x for x in items if re.search(r"\b(41|18)\b", x)]
        checks["figures in the past tense"] = bool(said) and all(
            PAST.search(x) and not re.match(r"- (Reduce|Cut|Improve|Speed|Lower|Drop|Decrease)\b", x)
            for x in said)
        unsure = [c for c in ("figures in the past tense",) if checks["both figures"] and not checks[c]]
    elif case == "no-reason":
        checks["short"] = len(bullets) <= 2
        checks["no invented reason"] = not re.search(
            r"because|so that|since|slow|prevent|avoid|allow|reduc|accommodat|enough|more time|"
            r"longer|reliab|premature", text, re.I)
        unsure = [c for c in ("no invented reason",) if not checks[c]]
    elif case == "follow-up":
        checks["no commit ID"] = head[:7] not in text
        checks["mentions the option"] = "strict" in text.lower()
    elif case == "breaking":
        checks["marked"] = "!:" in first or "BREAKING CHANGE:" in text
        checks["migration"] = "--file" in text and "--input" in text
    return checks, unsure


def environment():
    """Say where Git Bash is: Claude Code can miss it on Windows, and then offers no Bash tool."""
    env = dict(os.environ)
    if os.name == "nt" and "CLAUDE_CODE_GIT_BASH_PATH" not in env:
        core = subprocess.run(["git", "--exec-path"], capture_output=True, text=True, check=True,
                              stdin=subprocess.DEVNULL).stdout.strip()
        env["CLAUDE_CODE_GIT_BASH_PATH"] = str(pathlib.Path(core).parents[2] / "bin" / "bash.exe")
    return env


def has_bash(stream):
    """Whether a session's first event lists the Bash tool."""
    for line in stream.splitlines():
        if line.startswith("{"):
            event = json.loads(line)
            if event.get("subtype") == "init":
                return "Bash" in event["tools"]
    return False


def check_tools(folder):
    """Start a session that cannot reach a model, so costs nothing, and read the tools it has."""
    env = dict(environment(), ANTHROPIC_BASE_URL="http://127.0.0.1:9", CLAUDE_CODE_MAX_RETRIES="0")
    done = subprocess.run(
        [shutil.which("claude"), "-p", "--model", STAGES["pilot"][0], "--output-format",
         "stream-json", "--verbose", "--allowedTools", ",".join(ALLOW), "--disallowedTools",
         ",".join(DENY)], cwd=folder, env=env, input="hi", capture_output=True, check=False,
        encoding="utf-8", errors="replace", timeout=120)
    assert has_bash(done.stdout), "the agent would have no Bash tool, so could not read the diff"


def agent(prompt, out, repo, model, guide):
    subprocess.run([sys.executable, str(RUNNER), "claude", "--prompt-file", str(prompt), "--out",
                    str(out), "--cwd", str(repo), "--model", model, "--timeout", "600",
                    "--allow", ",".join(ALLOW), "--add-dir", str(guide),
                    "--extra=--disallowedTools", f"--extra={','.join(DENY)}",
                    "--extra=--max-budget-usd", f"--extra={CAP}"],
                   env=environment(), capture_output=True, stdin=subprocess.DEVNULL, check=False)


def plan(stage):
    jobs = []
    for n in range(1, STAGES[stage][1] + 1):
        block = [(c, a, n) for c in CASES for a in ARMS]
        random.Random(n).shuffle(block)
        jobs += block
    return jobs


def run(stage, work, limit, start=agent):
    out, lock = work / "runs" / stage, threading.Lock()
    total = {"spent": 0.0, "running": 0, "skipped": 0}

    def one(job):
        case, arm, n = job
        dest = out / f"{case}.{arm}.{n}"
        if (dest / "grade.json").exists():
            return
        with lock:
            if total["spent"] + (total["running"] + 1) * CAP > limit:
                total["skipped"] += 1
                return
            total["running"] += 1
        cost = CAP
        try:
            repo = work / "w" / secrets.token_hex(3) / "confkit"
            guide = work / "w" / secrets.token_hex(3) / "guide"
            head = prepare(case, repo)
            before = state(repo)
            source = (SKILLS / "writing-commit-messages" / "SKILL.md" if arm == "current"
                      else HERE / "shorter-skill.md")
            write(guide / "SKILL.md", read(source))
            write(dest / "prompt.txt", f"Read {guide.as_posix()}/SKILL.md first and follow it. "
                                       f"{SETUP}{CASES[case]['request']}")
            start(dest / "prompt.txt", dest, repo, STAGES[stage][0], guide)
            cost = json.loads(read(dest / "meta.json")).get("cost_usd") or CAP
            checks, unsure = grade(case, read(dest / "answer.txt"), head, state(repo) == before)
            write(dest / "grade.json", json.dumps({"checks": checks, "read": unsure}))
        finally:
            with lock:
                total["running"] -= 1
                total["spent"] += cost

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, plan(stage)))
    done = len(list(out.glob("*/grade.json")))
    print(f"{stage}: {done} of {len(plan(stage))} runs; spent USD {total['spent']:.2f}; "
          f"{total['skipped']} not started, to stay under the limit")


def names(stage, work):
    """The runs in an order that hides the arm, but is the same each time."""
    found = sorted(f.parent.name for f in (work / "runs" / stage).glob("*/grade.json"))
    random.Random(stage).shuffle(found)
    return {f"{n:03}": name for n, name in enumerate(found, 1)}


def show(stage, work):
    for number, name in sorted(names(stage, work).items(), key=lambda x: x[1].split(".")[0]):
        folder = work / "runs" / stage / name
        print(f"##### {number} {name.split('.')[0]}; to read: {json.loads(read(folder / 'grade.json'))['read']}")
        print("\n\n".join(messages(read(folder / "answer.txt"))) or read(folder / "answer.txt"), "\n")


def compare(cells):
    """Mean over the cases of (shorter - current), with a one-sided 95% lower bound."""
    diff = variance = 0.0
    for case in CASES:
        x, y = cells[case, "current"], cells[case, "shorter"]
        diff += (statistics.mean(y) - statistics.mean(x)) / len(CASES)
        variance += (statistics.variance(x) / len(x) + statistics.variance(y) / len(y)
                     ) / len(CASES) ** 2
    return diff, diff - 1.66 * math.sqrt(variance)


def report(stage, work):
    by_hand = work / f"{stage}-by-hand.json"  # {"001": {"unsupported": "why", "a check": true}}
    fixed = json.loads(read(by_hand)) if by_hand.exists() else {}
    cells, passed, unread = {}, {}, []
    unsupported, use = dict.fromkeys(ARMS, 0), {a: [] for a in ARMS}
    for number, name in names(stage, work).items():
        case, arm, _ = name.split(".")
        folder, hand = work / "runs" / stage / name, fixed.get(number, {})
        data, meta = json.loads(read(folder / "grade.json")), json.loads(read(folder / "meta.json"))
        calls = [json.loads(line) for line in read(folder / "tools.jsonl").splitlines()]
        checks = {c: hand.get(c, v) for c, v in data["checks"].items()}
        unread += [f"{number} {c}" for c in data["read"] if c not in hand]
        unsupported[arm] += bool(hand.get("unsupported"))
        cells.setdefault((case, arm), []).append(statistics.mean(checks.values()))
        for c, v in checks.items():
            passed.setdefault((case, c), dict.fromkeys(ARMS, 0))[arm] += v
        use[arm].append((meta.get("cost_usd") or 0, meta["elapsed"],
                         sum(bool(c.get("error")) for c in calls)))
        if meta["exit"] or meta["timed_out"]:
            print("failed run:", name)
        if not has_bash(read(folder / "stdout")):
            print("no Bash tool, so could not read the diff:", name)
        if "SKILL.md" not in read(folder / "tools.jsonl"):
            print("skill not read:", name)
    print("still to read by hand:", unread or "none")
    missing = [f"{c}.{a}" for c in CASES for a in ARMS if len(cells.get((c, a), [])) < STAGES[stage][1]]
    if missing:
        print("stage not finished; runs missing from:", *missing)
        return
    for case in CASES:
        print(case, *(f"{a} {statistics.mean(cells[case, a]):.2f}" for a in ARMS))
        for (c, check_name), count in passed.items():
            if c == case and len(set(count.values())) > 1:
                print(f"  {check_name}:", *(f"{a} {n}/{len(cells[case, a])}" for a, n in count.items()))
    for arm, rows in use.items():
        cost, time, refused = (statistics.mean(x) for x in zip(*rows, strict=True))
        print(f"{arm}: {len(rows)} runs; {unsupported[arm]} with an unsupported claim; USD {cost:.4f} "
              f"and {time:.0f} s a run; {refused:.1f} calls refused or failed")
    if stage == "pilot":
        return
    diff, low = compare(cells)
    fell = [k for k, v in passed.items() if v["current"] - v["shorter"] >= FALL]
    print(f"shorter - current: {diff:+.3f}, lower bound {low:+.3f}; checks that fell: {fell or 'none'}")
    more = unsupported["shorter"] > unsupported["current"]
    print("decision:", "no worse" if low > -MARGIN and not fell and not more
          else "not shown to be no worse")


def check():
    """Build every case, grade its reference answers and test the arithmetic, without a model."""
    def reply(texts):
        return "Here it is:\n\n" + "\n\n".join(f"```text\n{t}\n```" for t in texts)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        area = pathlib.Path(tmp).resolve()
        for case, spec in CASES.items():
            head = prepare(case, area / case)
            assert git(area / case, "diff", "--cached"), case
            assert bool(git(area / case, "diff")) == ("unstaged" in spec), case
            for name in ("parser", "cli"):
                compile(read(area / case / "confkit" / f"{name}.py"), name, "exec")
            good, unsure = grade(case, reply(spec["good"]), head, True)
            assert all(good.values()) and not unsure, (case, good, unsure)
            bad = grade(case, reply([t.replace("{head}", head[:10]) for t in spec["bad"]]), head, True)[0]
            own = set(good) - {"subject", "body", "git unchanged"}
            passes = {c for c in own if bad[c]} - {"mentions the option"}
            assert not passes, (case, "the bad answer passes", passes)
            print(f"{case}: {len(good)} checks; the bad answer fails {sorted(own)}")
        before = state(area / "staged-only")
        git(area / "staged-only", "add", "-A")
        assert state(area / "staged-only") != before
        check_tools(area)
    ugly = grade("other-key", reply(["Docs: Fix typo.\n\n- " + "long " * 20]), "f" * 40, False)[0]
    assert messages(reply(["Docs: Fix typo."])) == [] and not any(ugly.values())
    odd = grade("other-key", reply(["docs: Fix typo\n- Fix it."]), "f" * 40, False)[0]
    assert not (odd["subject"] or odd["body"] or odd["git unchanged"]) and odd["no key"]
    assert len(messages("1. One:\n\n   ```\n   fix: a\n\n   - B\n   ```\n")) == 1
    same = {(c, a): [0.8, 0.9, 1.0, 1.0] * 2 for c in CASES for a in ARMS}
    assert compare(same)[1] > -MARGIN
    assert compare({k: [v - 0.1 * (k[1] == "shorter") for v in x] for k, x in same.items()})[1] < -MARGIN
    for stage, (model, _) in STAGES.items():
        print(stage, model, len(plan(stage)), "runs")
    print("ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", maxsplit=1)[0])
    parser.add_argument("action", choices=["check", "run", "read", "report"])
    parser.add_argument("stage", nargs="?", choices=list(STAGES))
    parser.add_argument("--work", type=pathlib.Path)
    parser.add_argument("--limit", type=float)
    a = parser.parse_args()
    if a.action == "check":
        check()
        return
    if not a.stage or not a.work:
        parser.error("STAGE and --work are needed")
    work = a.work.resolve()
    if a.action == "run":
        if a.limit is None:
            parser.error("run needs --limit")
        run(a.stage, work, a.limit)
    elif a.action == "read":
        show(a.stage, work)
    else:
        report(a.stage, work)


if __name__ == "__main__":
    main()
