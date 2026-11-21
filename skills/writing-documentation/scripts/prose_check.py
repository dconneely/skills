#!/usr/bin/env python3
# Phrase families and several watch-list phrases adapted from humanizer's SKILL.md:
# https://github.com/blader/humanizer/blob/a32f24407364c74c812b43c15926d638bee1e072/SKILL.md
# SPDX-License-Identifier: MIT. Copyright (c) 2025 Siqi Chen. Modified: rewritten as
# regular expressions, with local plain-word, abbreviation, bold-label and link checks added.
# Full terms in ../LICENCE.
"""Read-only checks for filler, inflated words and unexpanded abbreviations in prose.

Each finding is a phrase to fix or defend, not proof of a fault. Code, quotations
and front matter are skipped. Relative link targets in a named file are checked to exist.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from bisect import bisect_right
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
LIST_ITEM = re.compile(r"^\s*(?:[-+*]|\d+[.)])\s+")
HEADING = re.compile(r"^ {0,3}#{1,6}\s+")
TABLE_SEPARATOR = re.compile(r"\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*")
REF_DEF = re.compile(r"^ {0,3}\[[^]]+\]:\s*(?:<([^>\n]+)>|([^\s>]+))?")
REF_TARGET = re.compile(r"^\s*(?:<([^>\n]+)>|([^\s>]+))")
BOLD_LABEL = re.compile(r"^\s*(?:[-+*]|\d+[.)])\s+\*\*[^*]+\*\*")
ABBREVIATION = re.compile(r"\b[A-Z][A-Z0-9]{1,5}(?=s?\b)")
# A curly-quoted span, written by code point so this file stays ASCII.
CURLY_QUOTE = chr(0x201C) + "[^" + chr(0x201D) + "]*" + chr(0x201D)

# Pattern families follow references/prose-patterns.md; keep the two in step.
PHRASES: dict[str, tuple[str, list[str]]] = {
    "contrast": (
        "Contrast with a claim nobody made? State the point directly.",
        [
            r"\bnot (?:just|only|merely|simply)\b[^.;:!?]{0,80}?\bbut\b",
            r"\b(?:it|this|that)(?:'s| is) not\b[^.!?]{0,80}?[;,.]\s*(?:it|this|that)(?:'s| is)\b",
            r"\b(?:this|that) (?:does not|doesn't) mean\b",
        ],
    ),
    "opener": (
        "Announces what follows. Make the point instead.",
        [
            r"\blet's (?:dive|explore|break|look|take a look|unpack)\b",
            r"\bhere(?:'s| is) (?:what you need to know|the thing)\b",
            r"\bwithout further ado\b",
            r"\bit(?:'s| is) worth (?:noting|mentioning|pointing out)\b",
            (
                r"\b(?:this|the following) (?:section|document|page|guide|article) "
                r"(?:describes|explains|outlines|covers|provides|aims|will)\b"
            ),
            r"\bin this (?:section|document|guide|article)\b",
            r"\bthe (?:hard|tricky|key|important|interesting) part (?:is|was)\b",
            r"\bthe real question is\b",
            r"\bnow that (?:we|you)(?:'ve| have)\b",
            r"\bwith (?:this|that|the \w+) (?:in place|done|complete|out of the way)\b",
            r"\bat (?:its|the) core\b",
        ],
    ),
    "closer": (
        "Restates or stages a point. Cut it, or add a fact.",
        [
            r"\b(?:that|this) is the (?:real|key|whole) (?:win|point|lesson)\b",
            r"\b(?:that|this) (?:distinction )?matters\.",
            r"\blet that sink in\b",
            r"(?:^|[.!?]\s+)(?:in summary|in conclusion|to summari[sz]e|overall|ultimately|in short),",
            r"\bthe bottom line\b",
            r"\bat the end of the day\b",
        ],
    ),
    "residue": (
        "Chat wrapper left in the text. Remove it.",
        [
            r"\bi hope this helps\b",
            r"\blet me know if\b",
            r"\b(?:great|good) question\b",
            r"(?:^|[.!?]\s+)(?:certainly|of course|absolutely|sure)!",
            r"\byou're absolutely right\b",
            r"\bwould you like me to\b",
            r"\bas of my (?:last|knowledge)\b",
        ],
    ),
    "hedge": (
        "Qualifier with no named unverified fact? State it plainly.",
        [
            r"\b(?:could|might|may) (?:potentially|possibly|perhaps)\b",
            r"\b(?:potentially|possibly) (?:could|might|may)\b",
            r"\bit (?:could|might) be argued\b",
            r"\bin (?:our|my) testing\b",
            r"\bas far as (?:we|i) know\b",
            r"\bshould work\b",
        ],
    ),
    "dash": (
        "Dash as a connector. Use a full stop, comma, colon or brackets.",
        # En and em dash, written by code point so this file stays ASCII.
        ["[" + chr(0x2013) + chr(0x2014) + "]", r"\s--\s"],
    ),
}

# Inflated words with a plain replacement, then words models overuse. Matched as
# whole words, case-insensitively; a trailing * allows any ending.
PLAIN: dict[str, str] = {
    "utilise*": "use",
    "utilize*": "use",
    "utilisation": "use",
    "utilization": "use",
    "leverag*": "use",
    "facilitat*": "help, allow or let",
    "commenc*": "start",
    "ascertain*": "find out",
    "endeavour*": "try",
    "prior to": "before",
    "in order to": "to",
    "due to the fact that": "because",
    "at this point in time": "now",
    "going forward": "cut it, or give a date",
    "with regard to": "about",
    "in terms of": "rephrase",
    "functionality": "feature, or what it does",
    "methodology": "method",
    "optimal": "best",
    "numerous": "many",
    "additionally": "also",
    "moreover": "cut it, or use also",
    "furthermore": "cut it, or use also",
    "significantly": "a figure, or cut it",
    "typically": "say how often, or cut it",
    "easy": "say what it takes",
    "easily": "say what it takes",
    "simply": "cut it",
    "serves as": "is",
    "stands as": "is",
    "boasts": "has",
}
OVERUSED = (
    "best-in-class", "bolster*", "comprehensive", "crucial", "cutting-edge", "delve*",
    "elevat*", "embark*", "empower*", "enhanc*", "ever-evolving", "foster*", "game-chang*",
    "garner*", "groundbreaking", "harness*", "holistic", "intricate", "journey", "landscape",
    "meticulous*", "multifaceted", "nuanced", "paradigm", "pivotal", "realm", "robust",
    "seamless*", "showcas*", "state-of-the-art", "streamlin*", "synerg*", "tapestry",
    "testament", "unlock*", "vibrant", "world-class",
)  # fmt: skip

# Abbreviations most technical readers know. Add others with --known.
KNOWN = frozenset((
    "AI", "ANSI", "API", "ASCII", "CD", "CI", "CLI", "CPU", "CSS", "CSV", "DNS", "EU", "FIXME", "GIF",
    "GNU", "GPG", "GPU", "GUI", "HOME", "HTML", "HTTP", "HTTPS", "ID", "IDE", "II", "III", "IP", "IV",
    "JPEG", "JSON", "MAY", "MIT", "MUST", "NOT", "NOTE", "OK", "OS", "PATH", "PDF", "PNG", "POSIX", "PR",
    "RAM", "README", "REQUIRED", "REST", "SDK", "SHA", "SHOULD", "SQL", "SSH", "SSL", "SVG",
    "TCP", "TLS", "TODO", "TOML", "UI", "UK", "UNIX", "URL", "US", "USB", "UTC", "UTF", "UUID", "WSL", "XML",
    "YAML",
))  # fmt: skip


def word_pattern(word: str) -> str:
    stem = re.escape(word.rstrip("*")).replace(r"\ ", r"\s+")
    return rf"\b{stem}\w*" if word.endswith("*") else rf"\b{stem}\b"


RULES: list[tuple[str, str, re.Pattern[str]]] = [
    (rule, message, re.compile(pattern, re.IGNORECASE))
    for rule, (message, patterns) in PHRASES.items()
    for pattern in patterns
]
RULES += [
    (
        "plain-word",
        f"Inflated wording; prefer: {plain}.",
        re.compile(word_pattern(word), re.IGNORECASE),
    )
    for word, plain in PLAIN.items()
]
RULES += [
    (
        "overused-word",
        "Overused in model prose; say what it does.",
        re.compile(word_pattern(word), re.IGNORECASE),
    )
    for word in OVERUSED
]


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    rule: str
    text: str
    message: str


def _blank(match: re.Match[str]) -> str:
    return " " * len(match[0])


def _keep_group1(match: re.Match[str]) -> str:
    prefix = match.start(1) - match.start(0)
    suffix = match.end(0) - match.end(1)
    return (" " * prefix) + match[1] + (" " * suffix)


def clean_inline(text: str) -> str:
    """Blank out literals and quotations with equal-length spaces to preserve offsets."""
    text = re.sub(r"(`+)(.+?)\1", _blank, text)
    text = re.sub(r"!?\[([^]]*)\]\([^)]*\)", _keep_group1, text)
    text = re.sub(r"!?\[([^]]*)\]\[[^]]*\]", _keep_group1, text)
    text = re.sub(r"(?:https?://|www\.)[^\s<>]+", _blank, text)
    text = re.sub(r"<[^>]+>", _blank, text)
    text = re.sub(r'"[^"]*"|' + CURLY_QUOTE, _blank, text)
    return text


def table_cells(stripped: str) -> list[str]:
    """Split a Markdown table row into cells, ignoring escaped pipes and pipes in inline code."""
    inner = stripped.strip("|")
    cells: list[str] = []
    start = 0
    ticks = 0
    i = 0
    while i < len(inner):
        ch = inner[i]
        if ch == "\\" and ticks == 0 and i + 1 < len(inner):
            i += 2
            continue
        if ch == "`":
            run = 1
            while i + run < len(inner) and inner[i + run] == "`":
                run += 1
            if ticks == 0:
                ticks = run
            elif run == ticks:
                ticks = 0
            i += run
            continue
        if ch == "|" and ticks == 0:
            cells.append(inner[start:i])
            start = i + 1
        i += 1
    cells.append(inner[start:])
    return cells


def link_targets(raw: str) -> list[str]:
    """Return inline link and image targets.

    Matching from "](" finds a link whose text Prettier wrapped onto an earlier line.
    """
    raw = re.sub(r"(`+)(.+?)\1", " ", raw)
    return [a or b for a, b in re.findall(r"\]\(\s*(?:<([^>\n]+)>|([^)\s>]+))", raw)]


def broken_link(target: str, base: Path) -> bool:
    """True for a relative link whose file or directory does not exist under base."""
    if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|#|/)", target, re.IGNORECASE):
        return False
    path = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
    return bool(path) and not (base / path).exists()


def paragraphs(text: str):
    """Yield ("prose" | "heading", [(line, text), ...]) per block, ("bold-run", line)
    and ("link", (line, target))."""
    block: list[tuple[int, str]] = []
    fence_char, fence_length = "", 0
    frontmatter = comment = pending_ref = False
    bold_run: list[int] = []

    def flush(kind: str = "prose"):
        if block:
            yield (kind, list(block))
            block.clear()

    for number, raw in enumerate(text.splitlines(), 1):
        if number == 1 and raw.strip() == "---":
            frontmatter = True
            continue
        if frontmatter:
            frontmatter = raw.strip() not in ("---", "...")
            continue
        fence = FENCE.match(raw)
        if fence_char:
            if fence and fence[1][0] == fence_char and len(fence[1]) >= fence_length:
                fence_char = ""
            continue
        if fence and not comment:
            yield from flush()
            bold_run = []
            pending_ref = False
            fence_char, fence_length = fence[1][0], len(fence[1])
            continue
        while comment or "<!--" in raw:
            if not comment:
                before, raw = raw.split("<!--", 1)
                comment = True
            else:
                before = ""
            if "-->" not in raw:
                raw = before
                break
            raw = before + raw.split("-->", 1)[1]
            comment = False
        stripped = raw.strip()
        if pending_ref:
            pending_ref = False
            if stripped and not REF_DEF.match(raw):
                target_match = REF_TARGET.match(raw)
                if target_match:
                    yield ("link", (number, target_match[1] or target_match[2]))
                    continue
        if LIST_ITEM.match(raw):
            bold_run = bold_run + [number] if BOLD_LABEL.match(raw) else []
            if len(bold_run) == 3:
                yield ("bold-run", bold_run[0])
        elif stripped and not raw.startswith((" ", "\t")):
            bold_run = []
        if not stripped or stripped.startswith(">") or TABLE_SEPARATOR.fullmatch(raw):
            yield from flush()
            continue
        indented_code = raw.startswith(("    ", "\t")) and not block and not LIST_ITEM.match(raw)
        if indented_code or re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", raw):
            yield from flush()
            continue
        if not block:
            ref = REF_DEF.match(raw)
            if ref:
                target = ref[1] or ref[2]
                if target:
                    yield ("link", (number, target))
                else:
                    pending_ref = True
                continue
        for target in link_targets(raw):
            yield ("link", (number, target))
        if HEADING.match(raw):
            yield from flush()
            block.append((number, HEADING.sub("", raw).strip()))
            yield from flush("heading")
            continue
        if stripped.startswith("|"):
            yield from flush()
            for cell in table_cells(stripped):
                block.append((number, cell.strip()))
                yield from flush()
            continue
        if LIST_ITEM.match(raw):
            yield from flush()
            raw = LIST_ITEM.sub("", raw, count=1)
        block.append((number, raw.strip()))
    yield from flush()
    if frontmatter:
        raise ValueError("Unterminated YAML front matter.")
    if fence_char:
        raise ValueError("Unterminated fenced code block.")
    if comment:
        raise ValueError("Unterminated HTML comment.")


def check_text(
    text: str,
    filename: str = "<stdin>",
    known: set[str] | None = None,
    base: Path | None = None,
) -> list[Finding]:
    """Check text; with base, the directory relative links resolve against, check those too."""
    known = KNOWN | (known or set())
    findings: list[Finding] = []
    seen: set[str] = set()
    for kind, item in paragraphs(text):
        if kind == "link":
            line, target = item
            if base is not None and broken_link(target, base):
                findings.append(
                    Finding(filename, line, "broken-link", target,
                            "Relative link target does not exist.")
                )
            continue
        if kind == "bold-run":
            findings.append(
                Finding(filename, item, "bold-labels", "**...**",
                        "Every list item opens with a bold label. Keep bold only where it adds emphasis.")
            )
            continue
        starts, offset = [], 0
        for _, content in item:
            starts.append(offset)
            offset += len(content) + 1
        joined = clean_inline(" ".join(content for _, content in item))

        def line_of(position: int, item=item, starts=starts) -> int:
            return item[max(0, bisect_right(starts, position) - 1)][0]

        for rule, message, pattern in RULES:
            for match in pattern.finditer(joined):
                findings.append(Finding(filename, line_of(match.start()), rule, match[0].strip(), message))
        # Headings and titles rarely expand an abbreviation; the first prose use should.
        for match in ABBREVIATION.finditer(joined if kind == "prose" else ""):
            word = match[0]
            if word in known or word in seen or not re.search(r"[A-Z].*[A-Z]", word):
                continue
            seen.add(word)
            before, after = joined[: match.start()], joined[match.end():]
            if before.endswith("(") or re.match(r"s?\s*\(", after):
                continue
            findings.append(
                Finding(filename, line_of(match.start()), "abbreviation", word,
                        "First use is not expanded. Expand it, or pass --known if every reader knows it.")
            )
    findings.sort(key=lambda finding: finding.line)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--known", default="", help="Comma-separated abbreviations every reader knows.")
    parser.add_argument("paths", nargs="+", help="UTF-8 files, or - for standard input.")
    args = parser.parse_args(argv)
    known = {word.strip() for word in args.known.split(",") if word.strip()}
    findings: list[Finding] = []
    for filename in args.paths:
        try:
            if filename == "-":
                findings.extend(check_text(sys.stdin.read(), filename, known))
            else:
                path = Path(filename)
                text = path.read_text(encoding="utf-8")
                findings.extend(check_text(text, filename, known, path.parent))
        except (OSError, UnicodeError, ValueError) as error:
            print(f"{filename}: {error}", file=sys.stderr)
            return 2
    if args.format == "json":
        print(json.dumps({"findings": [asdict(finding) for finding in findings]}, indent=2))
    else:
        for f in findings:
            print(f"{f.file}:{f.line}: [{f.rule}] {f.text}: {f.message}")
        print(f"{len(findings)} finding(s) to fix or defend; meaning and audience are not checked.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
