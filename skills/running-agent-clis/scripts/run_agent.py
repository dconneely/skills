#!/usr/bin/env python3
"""Run one agent CLI non-interactively from a prompt file, and save what it did.

Usage:
  python3 run_agent.py CLI --prompt-file FILE --out DIR [options]

CLI is claude, agy or opencode. The run starts with stdin closed, user-level configuration left
out where the CLI allows it, and a wall-clock limit that stops the whole process tree. DIR
receives:

  stdout, stderr   the CLI's raw output (a JSON-lines log of tool calls and answer)
  answer.txt       the final answer, read from the log
  tools.jsonl      one line per tool call: name, input, error (null when it succeeded)
  diff.patch       every change to the working directory, untracked files included (Git only)
  commits.txt      commits made during the run (Git only)
  meta.json        command, CLI version, model, working directory, exit status, time, counts

The exit status is the CLI's, or 124 when the time limit stopped it. An exit status of 0 does not
show the task completed: read answer.txt and the failed calls in tools.jsonl.

Options:
  --cwd DIR          working directory (default: the current one)
  --fresh ROOT       run in a new directory ROOT/<random hex> instead, a Git repository with one
                     commit holding a copy of --seed (or nothing)
  --seed DIR         files to copy into the --fresh directory
  --model NAME       model; without it the CLI's default is used and recorded as such
  --timeout SECONDS  wall-clock limit (default 600)
  --settings FILE    claude --settings, agy --settings, or opencode's OPENCODE_CONFIG
  --allow RULES      claude --allowedTools value, such as "Read,Bash(git:*),PowerShell(git:*)"
  --add-dir DIR      extra directory the agent may use (claude, agy); repeatable
  --write            claude: approve file edits (--permission-mode acceptEdits)
  --skills           keep skill discovery (claude); default leaves skills out
  --user-config      keep user-level configuration; default leaves it out where possible
  --extra ARG        pass ARG to the CLI unchanged; repeatable

opencode always runs with --auto, which approves every tool call the configuration does not deny:
pass --settings with deny rules for anything the run must not do.

On Windows, a process the CLI leaves behind after a normal exit is not stopped; on Unix the whole
process group is. Regression tests, with a stub in place of the CLI: run_agent_tests.py.
"""
import argparse
import json
import os
import platform
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import time

WINDOWS = os.name == "nt"
# A Windows command line holds about 32,000 characters; leave room for the rest of the command.
ARG_LIMIT = 30000
GIT_ENV = {"GIT_AUTHOR_NAME": "runner", "GIT_AUTHOR_EMAIL": "runner",
           "GIT_COMMITTER_NAME": "runner", "GIT_COMMITTER_EMAIL": "runner"}


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("cli", choices=["claude", "agy", "opencode"])
    p.add_argument("--prompt-file", required=True)
    p.add_argument("--out", required=True)
    where = p.add_mutually_exclusive_group()
    where.add_argument("--cwd")
    where.add_argument("--fresh")
    p.add_argument("--seed")
    p.add_argument("--model")
    p.add_argument("--timeout", type=float, default=600)
    p.add_argument("--settings")
    p.add_argument("--allow")
    p.add_argument("--add-dir", action="append", default=[])
    p.add_argument("--write", action="store_true")
    p.add_argument("--skills", action="store_true")
    p.add_argument("--user-config", action="store_true")
    p.add_argument("--extra", action="append", default=[])
    a = p.parse_args(argv)
    if a.seed and not a.fresh:
        p.error("--seed needs --fresh")
    return a


def fwd(path):
    """agy takes Windows paths in the D:/... form."""
    return path.replace("\\", "/")


def build(a, cwd, prompt, scratch):
    """Return (command, extra environment, stdin bytes or None, notes) for one run."""
    env, stdin, notes = {}, None, []
    long_prompt = len(prompt) > ARG_LIMIT
    if a.cli == "claude":
        cmd = ["claude", "-p", "--no-session-persistence", "--output-format", "stream-json",
               "--verbose"]
        if a.model:
            cmd += ["--model", a.model]
        if not a.user_config:
            cmd += ["--setting-sources", "project,local"]
            home = os.path.normcase(os.path.expanduser("~"))
            if os.path.normcase(os.path.abspath(cwd)).startswith(home + os.sep):
                notes.append("working directory is below the home directory, so ~/.claude/CLAUDE.md "
                             "and ~/.claude/rules/ still load")
        if not a.skills:
            cmd.append("--disable-slash-commands")
        if a.write:
            cmd += ["--permission-mode", "acceptEdits"]
        if a.settings:
            cmd += ["--settings", a.settings]
        if a.allow:
            cmd += ["--allowedTools", a.allow]
        for d in a.add_dir:
            cmd += ["--add-dir", d]
        cmd += a.extra
        if long_prompt:
            raise SystemExit(f"prompt is {len(prompt)} characters; claude takes it as an argument, "
                             f"limited to {ARG_LIMIT} here")
        cmd += ["--", prompt]  # a prompt after --allowedTools or --add-dir is read as their value
    elif a.cli == "agy":
        cmd = ["agy", "--output-format", "stream-json",
               "--print-timeout", f"{max(int(a.timeout) - 30, 30)}s"]
        if a.model:
            cmd += ["--model", a.model]
        if a.settings:
            cmd += ["--settings", fwd(a.settings)]
        for d in a.add_dir:
            cmd += ["--add-dir", fwd(d)]
        cmd += a.extra
        if not a.user_config:
            notes.append("agy has no flag to leave out ~/.gemini/GEMINI.md, user skills or MCP servers")
        if long_prompt:
            msg = {"event": "user", "message": {"role": "user", "content": prompt}}
            stdin = (json.dumps(msg) + "\n").encode("utf-8")
            cmd += ["--input-format", "stream-json", "-p", ""]
        else:
            cmd += ["-p", prompt]
    else:
        cmd = ["opencode", "run", "--standalone", "--archived", "--auto", "--format", "json"]
        if a.model:
            cmd += ["-m", a.model]
        cmd += a.extra
        env["PWD"] = cwd  # opencode takes its working directory from PWD when set
        if a.settings:
            env["OPENCODE_CONFIG"] = os.path.abspath(a.settings)
        else:
            notes.append("no --settings: --auto approves every tool call")
        if not a.user_config:
            env["OPENCODE_DISABLE_CLAUDE_CODE"] = "1"
            empty = os.path.join(scratch, "xdg-empty")
            os.makedirs(empty, exist_ok=True)
            env["XDG_CONFIG_HOME"] = empty
            notes.append("skills in ~/.agents/skills/ still load")
        if long_prompt:
            raise SystemExit(f"prompt is {len(prompt)} characters; opencode takes it as an argument, "
                             f"limited to {ARG_LIMIT} here")
        cmd.append(prompt)
    return cmd, env, stdin, notes


def git(cwd, *args, env=None):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=cwd, capture_output=True,
                       env=env, stdin=subprocess.DEVNULL, check=False)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def head(cwd):
    rc, out = git(cwd, "rev-parse", "--verify", "-q", "HEAD")
    return out.strip() if rc == 0 else None


def fresh(root, seed):
    path = os.path.join(root, secrets.token_hex(3))
    if seed:
        shutil.copytree(seed, path)
    else:
        os.makedirs(path)
    if not os.path.isdir(os.path.join(path, ".git")):
        env = dict(os.environ, **GIT_ENV)
        for args in (["init", "-q"], ["add", "-A"],
                     ["-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", "start"]):
            subprocess.run(["git", *args], cwd=path, env=env, check=True, capture_output=True,
                           stdin=subprocess.DEVNULL)
    return path


def changes(cwd, start):
    """Diff from the starting commit to the working directory, untracked files included, without
    touching the repository's own index."""
    fd, index = tempfile.mkstemp(prefix="run-agent-index-")
    os.close(fd)
    os.remove(index)
    env = dict(os.environ, GIT_INDEX_FILE=index)
    try:
        git(cwd, "read-tree", start, env=env)
        git(cwd, "add", "-A", env=env)
        return git(cwd, "diff", "--cached", "--binary", start, env=env)[1]
    finally:
        if os.path.exists(index):
            os.remove(index)


def execute(cmd, cwd, env, stdin, timeout, out_dir):
    """Run cmd with stdin closed (or fed), stop the process tree on timeout.
    Return (exit status, timed out, elapsed seconds)."""
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else \
        {"start_new_session": True}
    start = time.monotonic()
    with open(os.path.join(out_dir, "stdout"), "wb") as so, \
            open(os.path.join(out_dir, "stderr"), "wb") as se:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=so, stderr=se,
                             stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
                             **kw)
        if stdin is not None:
            p.stdin.write(stdin)
            p.stdin.close()
        try:
            rc, timed_out = p.wait(timeout=timeout), False
        except subprocess.TimeoutExpired:
            rc, timed_out = None, True
        if WINDOWS:
            if timed_out:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True,
                               check=False)
        else:
            try:  # also clears anything left in the group after a normal exit
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
        if timed_out:
            p.wait()
            rc = 124
    return rc, timed_out, round(time.monotonic() - start, 1)


def events(path):
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line.startswith("{"):
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def tool_calls(cli, evs):
    """List of {name, input, error} from a JSON-lines log."""
    calls = []
    if cli == "claude":
        errors = {}
        for e in evs:
            if e.get("type") == "user":
                for c in (e.get("message") or {}).get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                        errors[c.get("tool_use_id")] = str(c.get("content"))
        for e in evs:
            if e.get("type") == "assistant":
                for c in (e.get("message") or {}).get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        calls.append({"name": c.get("name"), "input": c.get("input", {}),
                                      "error": errors.get(c.get("id"))})
    elif cli == "agy":
        seen = {}
        for e in evs:
            s = e.get("step_update")
            if not s or s.get("step_type") != "tool":
                continue
            info = s.get("tool_info") or {}
            key = (s.get("conversation_id"), s.get("step_index"))
            err = (info.get("error") or {}).get("message") if s.get("state") == "ERROR" else None
            if key not in seen:
                seen[key] = len(calls)
                calls.append({"name": s.get("tool_name"), "input": info.get("parameters", {}),
                              "error": err})
            elif err:
                calls[seen[key]]["error"] = err
    else:
        for e in evs:
            if e.get("type") == "tool_use":
                st = (e.get("part") or {}).get("state") or {}
                calls.append({"name": e["part"].get("tool"), "input": st.get("input", {}),
                              "error": st.get("error") if st.get("status") == "error" else None})
    return calls


def final_answer(cli, evs):
    if cli == "claude":
        # A run that waits for a background subagent writes a result before and after: use the last
        return next((e.get("result") or "" for e in reversed(evs) if e.get("type") == "result"), "")
    if cli == "agy":
        return next(((e.get("result") or {}).get("response") or ""
                     for e in evs if e.get("event") == "result"), "")
    # Text parts also carry notes written between tool calls: the answer is the text after the
    # last step that ended in tool calls, and there is none unless a step ended with "stop".
    reasons = [(e.get("part") or {}).get("reason") for e in evs if e.get("type") == "step_finish"]
    if "stop" not in reasons:
        return ""
    start = max((i for i, e in enumerate(evs) if e.get("type") == "step_finish"
                 and (e.get("part") or {}).get("reason") == "tool-calls"), default=-1)
    return "\n".join((e.get("part") or {}).get("text", "") for e in evs[start + 1:]
                     if e.get("type") == "text")


def cost(cli, evs):
    if cli == "claude":
        return next((e.get("total_cost_usd") for e in reversed(evs) if e.get("type") == "result"), None)
    if cli == "opencode":
        costs = [(e.get("part") or {}).get("cost") for e in evs if e.get("type") == "step_finish"]
        costs = [c for c in costs if isinstance(c, (int, float))]
        return round(sum(costs), 6) if costs else None
    return None


def version(exe):
    try:
        r = subprocess.run([exe, "--version"], capture_output=True, timeout=60,
                           stdin=subprocess.DEVNULL, check=False)
        return r.stdout.decode("utf-8", "replace").strip().splitlines()[0]
    except (OSError, subprocess.TimeoutExpired, IndexError):
        return None


def main(argv=None):
    a = parse_args(sys.argv[1:] if argv is None else argv)
    with open(a.prompt_file, encoding="utf-8") as f:
        prompt = f.read()
    out_dir = os.path.abspath(a.out)
    os.makedirs(out_dir, exist_ok=True)
    cwd = fresh(os.path.abspath(a.fresh), a.seed) if a.fresh else os.path.abspath(a.cwd or ".")
    cmd, extra_env, stdin, notes = build(a, cwd, prompt, out_dir)
    exe = shutil.which(cmd[0])  # finds .cmd and .exe shims on Windows
    if not exe:
        raise SystemExit(f"{cmd[0]} not found on PATH")
    cmd[0] = exe
    start = head(cwd)
    rc, timed_out, elapsed = execute(cmd, cwd, dict(os.environ, **extra_env), stdin, a.timeout,
                                     out_dir)
    evs = events(os.path.join(out_dir, "stdout"))
    # agy's --print-timeout, set below the wall-clock limit, usually fires first
    timed_out = timed_out or any(e.get("event") == "result" and (e.get("result") or {}).get(
        "finished_reason") == "print_timeout" for e in evs)
    calls = tool_calls(a.cli, evs)
    answer = final_answer(a.cli, evs)
    with open(os.path.join(out_dir, "answer.txt"), "w", encoding="utf-8") as f:
        f.write(answer)
    with open(os.path.join(out_dir, "tools.jsonl"), "w", encoding="utf-8") as f:
        f.writelines(json.dumps(c, ensure_ascii=False) + "\n" for c in calls)
    commits, n_commits = "", 0
    if start:
        with open(os.path.join(out_dir, "diff.patch"), "w", encoding="utf-8") as f:
            f.write(changes(cwd, start))
        if head(cwd) != start:
            commits = git(cwd, "log", "--format=%H%n%B%n--", f"{start}..HEAD")[1]
            n_commits = int(git(cwd, "rev-list", "--count", f"{start}..HEAD")[1].strip() or 0)
        with open(os.path.join(out_dir, "commits.txt"), "w", encoding="utf-8") as f:
            f.write(commits)
    shown = list(cmd)
    if shown and shown[-1] == prompt:
        shown[-1] = "<prompt>"
    meta = {"cli": a.cli, "version": version(exe), "model": a.model or "default",
            "platform": platform.platform(), "cwd": cwd, "command": shown,
            "env": sorted(extra_env), "prompt_file": os.path.abspath(a.prompt_file),
            "exit": rc, "timed_out": timed_out, "elapsed": elapsed,
            "tool_calls": len(calls), "failed_calls": sum(c["error"] is not None for c in calls),
            "commits": n_commits,
            "answer_chars": len(answer), "cost_usd": cost(a.cli, evs), "notes": notes}
    with open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
    print(f"{a.cli} exit={rc} timed_out={timed_out} {elapsed}s tools={len(calls)} "
          f"failed={meta['failed_calls']} answer={len(answer)} chars -> {out_dir}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
