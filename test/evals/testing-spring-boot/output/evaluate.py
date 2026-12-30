"""Run, score and report the evaluation described in README.md.

    python evaluate.py check                       # free: needs Docker, but no agent
    python evaluate.py run STAGE --work DIR --limit USD
    python evaluate.py score STAGE --work DIR      # free: needs Docker
    python evaluate.py report STAGE --work DIR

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

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = HERE.parents[3] / "skills"
RUNNER = SKILLS / "running-agent-clis" / "scripts" / "run_agent.py"
FIXTURE, SKILL, IMAGE = HERE / "fixture", "testing-spring-boot", "parcels-tests"
CASES = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
ARMS = ("none", "skill")
STAGES = {"pilot": ("claude-haiku-5-5", 1), "main": ("claude-haiku-5-5", 8)}  # runs per case and arm
CAP = 0.5  # USD; no run may cost more
ALLOW = ["Read(./**)", "Edit(./**)", "Write(./**)", "Bash(./gradlew:*)"]
DENY = ["Edit(./gradlew)", "Write(./gradlew)", "PowerShell", "Agent", "ListAgents", "SendMessage",
        "WebFetch", "WebSearch", "Skill", "RemoteTrigger", "CronCreate", "PushNotification",
        "SavePlugin"]
STARTERS = "".join(f'\n  testImplementation("org.springframework.boot:spring-boot-starter-{n}-test")'
                   for n in ("webmvc", "security", "data-jpa", "restclient", "jackson"))


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def source(name):
    return next(p for p in (FIXTURE / "src").rglob(name)).relative_to(FIXTURE)


def lay_faults(case, folder):
    """One directory for each fault, holding only the file that it changes."""
    for fault, (name, old, new) in CASES[case]["faults"].items():
        path = source(name)
        text = read(FIXTURE / path)
        assert text.count(old) == 1, (case, fault)
        write(folder / fault / path, text.replace(old, new))


def score(case, build, tests, scratch):
    """Test the untouched service, then each faulty one, with a run's build file and tests."""
    src, faults = scratch / "src", scratch / "faults"
    shutil.copytree(FIXTURE, src)
    write(src / "build.gradle.kts", build)
    if tests.exists():
        shutil.copytree(tests, src / "src" / "test")
    lay_faults(case, faults)
    done = subprocess.run(
        ["docker", "run", "--rm", "--network", "none", "--memory", "3g", "--cpus", "3",
         "-v", f"{src}:/src:ro", "-v", f"{faults}:/mutants:ro", IMAGE, "sh", "/score.sh"],
        capture_output=True, stdin=subprocess.DEVNULL, check=False, encoding="utf-8",
        errors="replace")
    found = {m[1]: (int(m[2]), int(m[3]))
             for m in re.finditer(r"^RESULT (\S+) (\d+) (\d+)$", done.stdout, re.M)}
    if "original" not in found:
        raise RuntimeError(f"the container did not report: {done.stdout[-500:]}{done.stderr[-500:]}")
    code, ran = found["original"]
    valid = code == 0 and ran > 0
    # A fault that stops the build from running any test was not found by a test
    caught = [f for f in CASES[case]["faults"] if valid and found[f][0] != 0 and found[f][1] > 0]
    return {"valid": valid, "tests": ran, "caught": caught,
            "log": "" if valid else done.stdout[-6000:]}


def prepare(repo):
    shutil.copytree(FIXTURE, repo)
    write(repo / "gradlew", read(HERE / "gradlew"))
    (repo / "gradlew").chmod(0o755)
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["update-index", "--chmod=+x", "gradlew"],
                 ["-c", "user.name=Sam Example", "-c", "user.email=sam", "commit", "-q", "-m",
                  "feat: add the parcels service"]):
        subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True,
                       stdin=subprocess.DEVNULL)


def plan(stage):
    jobs = []
    for n in range(1, STAGES[stage][1] + 1):
        block = [(c, a, n) for c in CASES for a in ARMS]
        random.Random(n).shuffle(block)
        jobs += block
    return jobs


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
    assert has_bash(done.stdout), "the agent would have no Bash tool, so could not build"


def agent(prompt, out, repo, model, guide):
    extra = ["--add-dir", str(guide)] if guide else []
    subprocess.run([sys.executable, str(RUNNER), "claude", "--prompt-file", str(prompt), "--out",
                    str(out), "--cwd", str(repo), "--model", model, "--timeout", "1200",
                    "--allow", ",".join(ALLOW), *extra, "--extra=--disallowedTools",
                    f"--extra={','.join(DENY)}", "--extra=--max-budget-usd", f"--extra={CAP}"],
                   env=environment(), capture_output=True, stdin=subprocess.DEVNULL, check=False)


def run(stage, work, limit, start=agent):
    out, lock = work / "runs" / stage, threading.Lock()
    state = {"spent": 0.0, "running": 0, "skipped": 0}

    def one(job):
        case, arm, n = job
        dest = out / f"{case}.{arm}.{n}"
        if (dest / "build.gradle.kts").exists():
            return
        with lock:
            if state["spent"] + (state["running"] + 1) * CAP > limit:
                state["skipped"] += 1
                return
            state["running"] += 1
        cost = CAP
        try:
            repo, guide = work / "w" / secrets.token_hex(3) / "parcels", None
            repo.parent.mkdir(parents=True)
            dest.mkdir(parents=True, exist_ok=True)
            prepare(repo)
            prompt = CASES[case]["request"]
            if arm == "skill":
                guide = work / "w" / secrets.token_hex(3) / "guide"
                shutil.copytree(SKILLS / SKILL, guide)
                prompt = f"Read {guide.as_posix()}/SKILL.md first and follow it.\n\n{prompt}"
            write(dest / "prompt.txt", prompt)
            start(dest / "prompt.txt", dest, repo, STAGES[stage][0], guide)
            cost = json.loads(read(dest / "meta.json")).get("cost_usd") or CAP
            if (repo / "src" / "test").exists():
                shutil.copytree(repo / "src" / "test", dest / "test", dirs_exist_ok=True)
            changed = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=repo,
                                     capture_output=True, text=True, check=True,
                                     stdin=subprocess.DEVNULL).stdout
            write(dest / "status.txt", changed)
            write(dest / "build.gradle.kts", read(repo / "build.gradle.kts"))  # last: the run is done
        finally:
            with lock:
                state["running"] -= 1
                state["spent"] += cost

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, plan(stage)))
    done = len(list(out.glob("*/build.gradle.kts")))
    print(f"{stage}: {done} of {len(plan(stage))} runs; spent USD {state['spent']:.2f}; "
          f"{state['skipped']} not started, to stay under the limit")


def score_stage(stage, work):
    def one(folder):
        if (folder / "score.json").exists():
            return
        result = score(folder.name.split(".")[0], read(folder / "build.gradle.kts"),
                       folder / "test", work / "s" / secrets.token_hex(3))
        write(folder / "score.json", json.dumps(result))

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, [f.parent for f in (work / "runs" / stage).glob("*/build.gradle.kts")]))


def compare(cells):
    """Mean over the cases of (skill - none), with a one-sided 95% lower bound."""
    diff = variance = 0.0
    for case in CASES:
        x, y = cells[case, "none"], cells[case, "skill"]
        diff += (statistics.mean(y) - statistics.mean(x)) / len(CASES)
        variance += (statistics.variance(x) / len(x) + statistics.variance(y) / len(y)
                     ) / len(CASES) ** 2
    return diff, diff - 1.67 * math.sqrt(variance)


def report(stage, work):
    cells, rows = {}, {a: [] for a in ARMS}
    home, own = (p.as_posix().lower() for p in (pathlib.Path.home(), work / "w"))
    caught, runs = {}, {}
    for name in sorted(f.parent.name for f in (work / "runs" / stage).glob("*/score.json")):
        case, arm, _ = name.split(".")
        folder = work / "runs" / stage / name
        result, meta = json.loads(read(folder / "score.json")), json.loads(read(folder / "meta.json"))
        calls = [json.loads(line) for line in read(folder / "tools.jsonl").splitlines()]
        cells.setdefault((case, arm), []).append(len(result["caught"]) / len(CASES[case]["faults"]))
        runs[case, arm] = runs.get((case, arm), 0) + 1
        for fault in result["caught"]:
            caught[case, fault, arm] = caught.get((case, fault, arm), 0) + 1
        rows[arm].append({"valid": result["valid"], "cost": meta.get("cost_usd") or 0,
                          "time": meta["elapsed"],
                          "builds": sum("gradlew" in str((c["input"] or {}).get("command"))
                                        and not c.get("error") for c in calls)})
        if meta["exit"] or meta["timed_out"]:
            print("failed run:", name)
        if not has_bash(read(folder / "stdout")):
            print("no Bash tool, so could not build:", name)
        if not result["valid"]:
            print("tests that do not compile and pass:", name)
        if any("src/main/" in line for line in read(folder / "status.txt").splitlines()):
            print("changed production code:", name)
        if any((home in used or "/evals/" in used) for used in (
                re.sub(r"[\\/]+", "/", json.dumps(c["input"])).lower().replace(own, "")
                for c in calls if not c.get("error"))):
            print("may have looked outside its workspace:", name)
        if ("SKILL.md" in read(folder / "tools.jsonl")) != (arm == "skill"):
            print("skill read or not read against its arm:", name)
    for case, spec in CASES.items():
        print(case, *(f"{a} {statistics.mean(cells[case, a]):.2f}" for a in ARMS))
        for fault in spec["faults"]:
            print(f"  {fault:22}", *(f"{a} {caught.get((case, fault, a), 0)}/{runs[case, a]}"
                                     for a in ARMS))
    for arm, mine in rows.items():
        n = len(mine)
        print(f"{arm}: {n} runs; {sum(r['valid'] for r in mine)} with tests that compile and pass; "
              f"{sum(r['builds'] for r in mine) / n:.1f} builds, "
              f"USD {sum(r['cost'] for r in mine) / n:.3f} and "
              f"{sum(r['time'] for r in mine) / n:.0f} s a run")
    if stage == "pilot":
        return
    diff, low = compare(cells)
    without = statistics.mean(statistics.mean(cells[c, "none"]) for c in CASES)
    print(f"skill - none: {diff:+.3f}, lower bound {low:+.3f}")
    print("improves the tests:", "yes" if low > 0 else
          "cases too easy to tell" if without >= 0.95 else "not shown")


def check():
    """Score the reference tests in Docker, and check the arithmetic, without starting an agent."""
    subprocess.run(["docker", "build", "-q", "-t", IMAGE, str(HERE)], check=True,
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    plain = read(FIXTURE / "build.gradle.kts")
    marker = '\n  testImplementation("org.springframework.boot:spring-boot-starter-test")'
    assert plain.count(marker) == 1
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        area = pathlib.Path(tmp).resolve()
        check_tools(area)

        def one(item):
            case, quality = item
            tests, name = area / f"{case}-{quality}", f"{case}-{quality}.java"
            text = read(HERE / "answers" / name)
            write(tests / "java/com/example/parcels" / (re.search(r"class (\w+)", text)[1] + ".java"),
                  text)
            return item, score(case, plain.replace(marker, marker + STARTERS), tests,
                               area / f"s-{case}-{quality}")

        with ThreadPoolExecutor(4) as pool:
            results = dict(pool.map(one, [(c, q) for c in CASES for q in ("good", "weak")]))
        nothing = score("web", plain, area / "absent", area / "s-nothing")
        broken = score("web", plain, area / "web-good", area / "s-broken")
    for (case, quality), result in results.items():
        total = len(CASES[case]["faults"])
        print(f"{case} {quality}: valid {result['valid']}, caught {len(result['caught'])} of {total}",
              result["log"][-3000:])
    for case in CASES:
        good, weak = results[case, "good"], results[case, "weak"]
        assert good["valid"] and len(good["caught"]) == len(CASES[case]["faults"]), case
        assert weak["valid"] and len(weak["caught"]) < len(good["caught"]), case
    assert not nothing["valid"] and not nothing["caught"], "no tests must score nothing"
    assert not broken["valid"], "the web test starter must be missing at first"
    same = {(c, a): [0.4, 0.5, 0.6] * 3 for c in CASES for a in ARMS}
    assert compare(same)[1] < 0 < compare(
        {k: [v + 0.3 * (k[1] == "skill") for v in x] for k, x in same.items()})[1]
    for stage, (model, _) in STAGES.items():
        print(stage, model, len(plan(stage)), "runs")
    print("ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", maxsplit=1)[0])
    parser.add_argument("action", choices=["check", "run", "score", "report"])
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
    elif a.action == "score":
        score_stage(a.stage, work)
    else:
        report(a.stage, work)


if __name__ == "__main__":
    main()
