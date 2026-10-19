#!/usr/bin/env python3
"""Read-only structural checks for a threat model written from the skill's template.

Checks what can be checked mechanically: sections, IDs and references, the two-control rule,
attack trees, actions, standards identifiers, evidence paths and secret-shaped strings. It cannot
judge whether a threat is real or two controls are independent.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

SKILL_DIR = Path(__file__).resolve().parent.parent
ASVS_IDS = SKILL_DIR / "assets" / "asvs-5.0.0-requirement-ids.txt"
CWE_IDS = SKILL_DIR / "assets" / "cwe-4.20-mapping-usage.txt"

# Section titles as in templates/threat-model.md and the list in
# references/writing-the-report.md; keep the three in sync.
FULL_SECTIONS = [
    "summary",
    "scope and assumptions",
    "coverage",
    "system model",
    "assets and actors",
    "threats",
    "controls",
    "single points of failure",
    "residual risk",
    "action plan",
    "challenge log",
]
FOCUSED_SECTIONS = [
    "summary",
    "scope and assumptions",
    "system model",
    "threats",
    "controls",
    "single points of failure",
    "action plan",
]

PRIORITIES = ("critical", "high", "medium", "low")
FUNCTIONS = ("prevent", "detect", "limit", "recover")
EFFORTS = ("small", "medium", "large")
ACTION_STATUSES = ("open", "in progress", "done", "declined")
ACTION_FIELDS = ("action", "closes", "where", "done when", "effort", "risk", "status")

THREAT_ID = re.compile(r"\bTM-\d{3,}\b")
CONTROL_ID = re.compile(r"\bC-\d{3,}\b")
ACTION_ID = re.compile(r"\bACT-\d{3,}\b")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^##\s+(.+?)\s*#*\s*$")
SEPARATOR = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")

# Standards identifiers: the editions SKILL.md and references/owasp-categories.md use.
ASVS_REQ = re.compile(r"\b(?:v5\.0\.0-|V)(\d{1,2}\.\d{1,2}\.\d{1,2})\b")
TOP10 = re.compile(r"\bA(\d{2}):(\d{4})\b")
API = re.compile(r"\bAPI(\d{1,2}):(\d{4})\b")
LLM = re.compile(r"\bLLM(\d{2})(?::(\d{4}))?\b")
ASI = re.compile(r"\bASI(\d{2})\b")
CWE = re.compile(r"\bCWE-(\d+)\b")

SECRETS = [
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("API key", re.compile(r"\bsk-(?:ant-|live_|proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]

# A backticked evidence token is checked as a path only if it looks like one: it has a slash or a
# known file extension. Configuration keys such as `management.endpoints.web.exposure.include`
# have dots but neither, and are left alone.
PATH_EXTENSIONS = (
    "c", "cc", "cfg", "conf", "cpp", "cs", "css", "env", "go", "gradle", "h", "html", "ini",
    "java", "js", "json", "jsx", "kt", "kts", "md", "mjs", "php", "properties", "ps1", "py",
    "rb", "rs", "scala", "sh", "sql", "swift", "tf", "toml", "ts", "tsx", "txt", "xml", "yaml",
    "yml",
)
PATH_NAMES = ("Dockerfile", "Makefile", "Chart.yaml", "Jenkinsfile")


@dataclass(frozen=True)
class Finding:
    rule: str
    message: str


@dataclass
class Table:
    header: list[str]
    rows: list[dict[str, str]]


def split_row(line: str) -> list[str]:
    cells = re.split(r"(?<!\\)\|", line.strip())
    if cells and cells[0].strip() == "":
        cells = cells[1:]
    if cells and cells[-1].strip() == "":
        cells = cells[:-1]
    return [cell.strip() for cell in cells]


def strip_fences(lines: list[str]) -> list[str]:
    """Blank out fenced code, keeping line count, so tables inside fences are ignored."""
    out, fence = [], None
    for line in lines:
        match = FENCE.match(line)
        if fence is None and match:
            fence = match.group(1)[0]
            out.append("")
        elif fence is not None:
            if match and match.group(1)[0] == fence:
                fence = None
            out.append("")
        else:
            out.append(line)
    return out


def fenced_blocks(text: str) -> list[str]:
    blocks, current, fence = [], [], None
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence is None and match:
            fence, current = match.group(1)[0], []
        elif fence is not None and match and match.group(1)[0] == fence:
            blocks.append("\n".join(current))
            fence = None
        elif fence is not None:
            current.append(line)
    return blocks


def sections(text: str) -> dict[str, str]:
    result: dict[str, list[str]] = {}
    name = ""
    for line in strip_fences(text.splitlines()):
        match = HEADING.match(line)
        if match:
            name = match.group(1).strip().lower()
            result.setdefault(name, [])
        else:
            result.setdefault(name, []).append(line)
    return {key: "\n".join(value) for key, value in result.items()}


def tables(section_text: str) -> list[Table]:
    found, lines, i = [], section_text.splitlines(), 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and SEPARATOR.match(lines[i + 1].strip()):
            header = [cell.lower() for cell in split_row(lines[i])]
            rows, i = [], i + 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = split_row(lines[i])
                rows.append({header[j]: cells[j] if j < len(cells) else "" for j in range(len(header))})
                i += 1
            found.append(Table(header, rows))
        else:
            i += 1
    return found


def column(row: dict[str, str], *names: str) -> str:
    """The cell whose header is one of the names, else the first whose header contains one.

    Exact matches come first so that "id" finds the ID column, not "evidence".
    """
    for name in names:
        if name in row:
            return row[name]
    for key, value in row.items():
        if any(name in key for name in names):
            return value
    return ""


def id_rows(section_text: str, pattern: re.Pattern[str]) -> list[dict[str, str]]:
    rows = []
    for table in tables(section_text):
        for row in table.rows:
            if pattern.fullmatch(column(row, "id").strip("` ")):
                rows.append(row)
    return rows


def first_priority(value: str) -> str:
    """The rating before controls: the first priority word, so "high -> medium" is high."""
    match = re.search(r"\b(" + "|".join(PRIORITIES) + r")\b", value.lower())
    return match.group(1) if match else ""


def is_removed(row: dict[str, str]) -> bool:
    return any(re.search(r"\bremoved\b", value.lower()) for value in row.values())


LINE_SUFFIX = re.compile(r"(?::\d+(?:-\d+)?|#L\d+(?:-L?\d+)?)$")


def is_absolute(path: str) -> bool:
    """Absolute in either OS's form, since a report may be checked on another OS."""
    return PurePosixPath(path).is_absolute() or bool(PureWindowsPath(path).drive)


def evidence_paths(text: str, repo: Path) -> list[str]:
    """The backticked tokens in evidence text that name files, normalised to forward slashes.

    A token is a path if its last segment has a known file extension or name, if it ends with "/",
    if it is relative and its first segment exists in the repository, if it climbs out with "..",
    or if it is absolute and exists on this machine. Other tokens with a slash,
    such as routes (`/orders/{id}`), media types (`application/json`) and Kubernetes labels
    (`pod-security.kubernetes.io/enforce`), are left alone. Backslashes become slashes, so a path
    written on Windows is checked the same way everywhere.
    """
    paths = []
    for token in re.findall(r"`([^`\n]+)`", text):
        path = LINE_SUFFIX.sub("", token.strip().replace("\\", "/"))
        if not path or " " in path or "=" in path or "://" in path or path.startswith("$"):
            continue
        name = path.rstrip("/").rsplit("/", 1)[-1]
        known = name in PATH_NAMES or ("." in name and name.rsplit(".", 1)[-1].lower() in PATH_EXTENSIONS)
        first = path.split("/", 1)[0]
        if (
            known
            or path.startswith("~")
            or (path.endswith("/") and not is_absolute(path))
            or ("/" in path and not is_absolute(path) and first not in ("", ".", "..")
                and (repo / first).exists())
            or ("/" in path and path.startswith(".."))
            # An absolute token that exists here is a path, not a route, and is refused later.
            or (is_absolute(path) and os.path.exists(path))
        ):
            paths.append(path)
    return paths


def path_outside_repo(repo: Path, path: str) -> str:
    """Why an evidence path is not a file or directory inside the repository, or "" if it is.

    `repo / path` would discard the repository root for an absolute path, and `..` can climb out
    of it, so both are checked. The containment check is lexical: a link inside the repository is
    evidence of the repository's own content, wherever it points. Letter case is checked exactly,
    since a path that differs only in case passes on Windows and macOS but not on Linux.
    """
    if any(c in path for c in "*?["):
        return "is a pattern; name a file or directory"
    if path.startswith("~"):
        return "starts with ~; give it relative to the repository root"
    if is_absolute(path):
        return "is absolute; give it relative to the repository root"
    root = os.path.abspath(repo)
    candidate = os.path.normpath(os.path.join(root, path))
    try:
        inside = os.path.commonpath([root, candidate]) == root
    except ValueError:  # different drives on Windows
        inside = False
    if not inside:
        return "is outside the repository"
    current = root
    for part in os.path.relpath(candidate, root).split(os.sep):
        if part in (".", ""):
            continue
        if not os.path.isdir(current):
            return f"does not exist in {repo}"
        entries = os.listdir(current)
        if part not in entries:
            actual = next((e for e in entries if e.lower() == part.lower()), None)
            if actual is not None:
                return f"differs in case from '{actual}' in the repository"
            return f"does not exist in {repo}"
        current = os.path.join(current, part)
    if not (os.path.isfile(candidate) or os.path.isdir(candidate)):
        return f"does not exist in {repo}"
    return ""


def load_asvs_ids() -> set[str]:
    lines = ASVS_IDS.read_text(encoding="utf-8").splitlines()
    return {line.strip()[1:] for line in lines if line.strip() and not line.startswith("#")}


def load_cwe_usage() -> dict[str, tuple[str, str]]:
    """CWE ID -> (type, mapping usage), for the CWEs that are not deprecated."""
    usage = {}
    for line in CWE_IDS.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            number, kind, use = line.split()
            usage[number] = (kind, use)
    return usage


def check_text(text: str, repo: Path | None = None) -> list[Finding]:
    findings: list[Finding] = []

    def fail(rule: str, message: str) -> None:
        findings.append(Finding(rule, message))

    mode_match = re.search(r"\*\*Mode:\*\*\s*(full|focused)\b", text, re.IGNORECASE)
    mode = mode_match.group(1).lower() if mode_match else ""
    if not mode:
        fail("mode", "no '**Mode:** full' or '**Mode:** focused' line")
    revision = re.search(r"\*\*Revision modelled:\*\*[ \t]*([^\n]*)", text)
    if not revision or not revision.group(1).strip() or revision.group(1).strip().startswith("<!--"):
        fail("revision", "the revision modelled is not stated")

    parts = sections(text)
    for name in FOCUSED_SECTIONS if mode == "focused" else FULL_SECTIONS:
        if name not in parts:
            fail("section", f"missing section '## {name}' for {mode or 'full'} mode")

    comments = len(re.findall(r"<!--", text))
    if comments:
        fail("placeholder", f"{comments} template comment(s) left in the document")

    threats = id_rows(parts.get("threats", ""), THREAT_ID)
    controls = id_rows(parts.get("controls", ""), CONTROL_ID)
    actions = id_rows(parts.get("action plan", ""), ACTION_ID)

    def ids(rows: list[dict[str, str]]) -> list[str]:
        return [column(row, "id").strip("` ") for row in rows]

    for kind, rows in (("threat", threats), ("control", controls), ("action", actions)):
        seen: set[str] = set()
        for row_id in ids(rows):
            if row_id in seen:
                fail("duplicate-id", f"{kind} {row_id} is defined more than once")
            seen.add(row_id)

    defined = set(ids(threats)) | set(ids(controls)) | set(ids(actions))
    for pattern in (THREAT_ID, CONTROL_ID, ACTION_ID):
        for ref in sorted(set(pattern.findall(text)) - defined):
            fail("undefined-id", f"{ref} is referred to but not defined in its table")

    if not threats:
        fail("threats", "the threats table has no TM- rows")
    priority_of: dict[str, str] = {}
    for row in threats:
        row_id = column(row, "id").strip("` ")
        priority = first_priority(column(row, "priority"))
        priority_of[row_id] = "" if is_removed(row) else priority
        if not priority:
            fail("priority", f"{row_id} has no priority of critical, high, medium or low")
        if not column(row, "treatment"):
            fail("treatment", f"{row_id} has no treatment")

    function_of: dict[str, str] = {}
    covering: dict[str, list[str]] = {}
    for row in controls:
        row_id = column(row, "id").strip("` ")
        if is_removed(row):
            continue
        function = column(row, "function").lower()
        function_of[row_id] = next((f for f in FUNCTIONS if f in function), "")
        if not function_of[row_id]:
            fail("function", f"{row_id} has no function of prevent, detect, limit or recover")
        status = column(row, "status").lower()
        if "existing" in status and not column(row, "evidence"):
            fail("evidence", f"{row_id} is existing but cites no evidence")
        if "gap" in status:
            continue
        for threat_id in THREAT_ID.findall(column(row, "threat")):
            covering.setdefault(threat_id, []).append(row_id)

    single_points_text = parts.get("single points of failure", "")
    residual_text = parts.get("residual risk", "") + parts.get("action plan", "")
    trees = [block for block in fenced_blocks(text) if re.search(r"^\s*Goal:", block, re.MULTILINE)]
    for row in threats:
        row_id = column(row, "id").strip("` ")
        priority = priority_of.get(row_id, "")
        treatment = column(row, "treatment").lower()
        if priority not in ("critical", "high") or "eliminat" in treatment:
            continue
        if "accept" in treatment or "transfer" in treatment:
            if row_id not in residual_text:
                fail("residual-risk", f"{row_id} is {priority} and {treatment}, but not in residual risk")
            continue
        functions = {function_of.get(c, "") for c in covering.get(row_id, [])}
        two_controls = (
            len(covering.get(row_id, [])) >= 2
            and "prevent" in functions
            and functions & {"detect", "limit", "recover"}
        )
        if not two_controls and row_id not in single_points_text:
            fail(
                "two-control-rule",
                f"{row_id} is {priority} without a preventive and a detective, limiting or "
                "recovery control, and is not listed as a single point of failure",
            )
        if priority == "critical" and not any(row_id in tree for tree in trees):
            fail("attack-tree", f"{row_id} is critical but has no attack tree")

    for row in actions:
        row_id = column(row, "id").strip("` ")
        for field in ACTION_FIELDS:
            if not column(row, field):
                fail("action", f"{row_id} has no '{field}'")
        effort = column(row, "effort").lower()
        if effort and effort not in EFFORTS:
            fail("action", f"{row_id} effort '{effort}' is not small, medium or large")
        status = column(row, "status").lower()
        if status and not any(status.startswith(s) for s in ACTION_STATUSES):
            fail("action", f"{row_id} status '{status}' is not open, in progress, done or declined")
    closed = " ".join(column(row, "closes") for row in actions)
    for row in controls:
        row_id = column(row, "id").strip("` ")
        if "proposed" in column(row, "status").lower() and row_id not in closed:
            fail("action", f"{row_id} is proposed but no action closes it")
    if actions and not ACTION_ID.search(parts.get("summary", "")):
        fail("first-actions", "the summary names no action")

    findings.extend(check_identifiers(text))
    if repo is not None:
        # Only evidence cells are checked: prose elsewhere names routes and media types too.
        evidence = " ".join(column(row, "evidence") for row in controls)
        for table in tables(parts.get("system model", "")):
            evidence += " " + " ".join(column(row, "evidence") for row in table.rows)
        for path in sorted(set(evidence_paths(evidence, repo))):
            reason = path_outside_repo(repo, path)
            if reason:
                fail("evidence-path", f"evidence path '{path}' {reason}")
    for name, pattern in SECRETS:
        if pattern.search(text):
            fail("secret", f"text shaped like a {name}; describe the credential, not its value")
    return findings


def check_identifiers(text: str) -> list[Finding]:
    findings = []
    asvs = load_asvs_ids()
    for req in sorted(set(ASVS_REQ.findall(text))):
        if req not in asvs:
            findings.append(Finding("asvs", f"V{req} is not an ASVS 5.0.0 requirement"))
    for number, year in sorted(set(TOP10.findall(text))):
        if year != "2025" or not 1 <= int(number) <= 10:
            findings.append(Finding("owasp", f"A{number}:{year} is not an OWASP Top 10:2025 ID"))
    for number, year in sorted(set(API.findall(text))):
        if year != "2023" or not 1 <= int(number) <= 10:
            findings.append(Finding("owasp", f"API{number}:{year} is not an API Top 10:2023 ID"))
    for number, year in sorted(set(LLM.findall(text))):
        if (year and year != "2025") or not 1 <= int(number) <= 10:
            findings.append(Finding("owasp", f"LLM{number}:{year} is not an LLM Top 10 2025 ID"))
        elif not year:
            findings.append(Finding("owasp", f"LLM{number} has no edition year; write LLM{number}:2025"))
    for number in sorted(set(ASI.findall(text))):
        if not 1 <= int(number) <= 10:
            findings.append(Finding("owasp", f"ASI{number} is not an Agentic Top 10 2026 ID"))
    # MITRE's mapping usage: a category, view or deprecated entry is prohibited, and an abstract
    # weakness is discouraged, for mapping. references/owasp-categories.md asks for the most
    # specific weakness that fits, or none.
    cwe = load_cwe_usage()
    for number in sorted(set(CWE.findall(text)), key=int):
        kind, use = cwe.get(number, ("", ""))
        if not kind:
            findings.append(Finding("cwe", f"CWE-{number} is not a current CWE (4.20) entry"))
        elif use == "prohibited":
            findings.append(Finding("cwe", f"CWE-{number} is a {kind}; CWE prohibits it for mapping"))
        elif use == "discouraged":
            findings.append(
                Finding("cwe", f"CWE-{number} is discouraged for mapping; use a more specific weakness")
            )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", type=Path, help="the threat model, in Markdown")
    parser.add_argument("--repo", type=Path, help="repository root, to check that evidence paths exist")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        text = args.file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print(f"error: cannot read {args.file} as UTF-8: {error}", file=sys.stderr)
        return 2
    for data in (ASVS_IDS, CWE_IDS):
        if not data.is_file():
            print(f"error: {data} is missing; reinstall the skill", file=sys.stderr)
            return 2
    if args.repo is not None and not args.repo.is_dir():
        print(f"error: {args.repo} is not a directory", file=sys.stderr)
        return 2
    findings = check_text(text, args.repo)
    if args.format == "json":
        print(json.dumps({"file": str(args.file), "findings": [asdict(f) for f in findings]}, indent=2))
    else:
        for finding in findings:
            print(f"FAIL {finding.rule}: {finding.message}")
        print(f"{len(findings)} problem(s) in {args.file}" if findings else f"OK: {args.file}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
