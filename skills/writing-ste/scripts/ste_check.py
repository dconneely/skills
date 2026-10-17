#!/usr/bin/env python3
"""Read-only, approximate STE structural checks; no dictionary or semantic validation."""

from __future__ import annotations

import argparse
import json
import re
import sys
from bisect import bisect_right
from dataclasses import asdict, dataclass
from pathlib import Path

LIMITS = {"procedural": 20, "descriptive": 25}
MODE_MARKER = re.compile(r"<!--\s*ste:\s*(procedural|descriptive)\s*-->")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
LIST_ITEM = re.compile(r"^ {0,3}(?:[-+*]|\d+[.)])\s+")
TABLE_SEPARATOR = re.compile(r"\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*")
TOKEN = re.compile(r"\w+(?:[-'\u2019]\w+)*", re.UNICODE)
SENTENCE_END = re.compile(r"[.!?](?=\s|$)|:(?=\s*$)")


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    mode: str
    rule: str
    message: str


def clean_inline(text: str) -> str:
    """Keep literals as one opaque word and link labels as prose."""
    text = re.sub(r"(`+)(.+?)\1", " literal ", text)
    text = re.sub(r"!?\[([^]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"!?\[([^]]+)\]\[[^]]*\]", r"\1", text)
    text = re.sub(r"(?:https?://|www\.)[^\s<>]+", " literal ", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r'"[^"]*"', " literal ", text)
    return text


def word_count(text: str) -> int:
    text = re.sub(
        r"\b\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?\s+"
        r"(?:ns|us|ms|s|min|h|mm|cm|m|km|mg|g|kg|B|KB|MB|GB|TB)\b",
        " measure ",
        text,
    )
    text = re.sub(r"\b\d+(?:\.\d+)+(?:-\d+(?:\.\d+)+)?\b", " number ", text)
    return len(TOKEN.findall(text))


def check_text(text: str, mode: str, filename: str = "<stdin>") -> list[Finding]:
    if mode not in LIMITS:
        raise ValueError(f"Unsupported mode: {mode}")
    findings: list[Finding] = []
    paragraph: list[tuple[int, str]] = []
    fence_char = ""
    fence_length = 0
    frontmatter = False
    comment = False

    def flush() -> None:
        if not paragraph:
            return
        starts = []
        offset = 0
        for _, content in paragraph:
            starts.append(offset)
            offset += len(content) + 1
        joined = " ".join(content for _, content in paragraph)

        def source_line(position: int) -> int:
            return paragraph[max(0, bisect_right(starts, position) - 1)][0]

        for match in re.finditer(";", joined):
            findings.append(
                Finding(
                    filename,
                    source_line(match.start()),
                    mode,
                    "semicolon",
                    "Review the semicolon and split the sentence without changing its meaning.",
                )
            )
        beginning = 0
        for end in [match.end() for match in SENTENCE_END.finditer(joined)] + [
            len(joined)
        ]:
            sentence = joined[beginning:end]
            count = word_count(sentence)
            if count > LIMITS[mode]:
                position = beginning + len(sentence) - len(sentence.lstrip())
                findings.append(
                    Finding(
                        filename,
                        source_line(position),
                        mode,
                        "sentence-length",
                        f"{count} approximate words; {mode} budget is {LIMITS[mode]}.",
                    )
                )
            beginning = end
        paragraph.clear()

    for line_number, raw in enumerate(text.splitlines(), 1):
        if line_number == 1 and raw.strip() == "---":
            frontmatter = True
            continue
        if frontmatter:
            if raw.strip() in ("---", "..."):
                frontmatter = False
            continue
        fence = FENCE.match(raw)
        if fence_char:
            if (
                fence
                and fence[1][0] == fence_char
                and len(fence[1]) >= fence_length
                and not raw[fence.end() :].strip()
            ):
                fence_char = ""
            continue
        if fence and not comment:
            flush()
            fence_char, fence_length = fence[1][0], len(fence[1])
            continue
        if not comment and MODE_MARKER.fullmatch(raw.strip()):
            flush()
            mode = MODE_MARKER.fullmatch(raw.strip())[1]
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
            _, after = raw.split("-->", 1)
            raw = before + after
            comment = False
        if not raw.strip():
            flush()
            continue
        if re.match(r"^ {0,3}(?:#{1,6}\s|\[[^]]+\]:\s)", raw):
            flush()
            continue
        if raw.startswith(("    ", "\t")):
            flush()
            continue
        if re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,}|={3,})\s*", raw):
            flush()
            continue
        if TABLE_SEPARATOR.fullmatch(raw):
            flush()
            continue
        if raw.lstrip().startswith("|") and raw.count("|") >= 2:
            flush()
            for cell in raw.strip().strip("|").split("|"):
                paragraph.append((line_number, clean_inline(cell)))
                flush()
            continue
        if LIST_ITEM.match(raw):
            flush()
            raw = LIST_ITEM.sub("", raw, count=1)
        raw = re.sub(r"^ {0,3}(?:>\s*)+", "", raw)
        paragraph.append((line_number, clean_inline(raw)))
        if raw.rstrip().endswith(":"):
            flush()
    flush()
    if frontmatter:
        raise ValueError("Unterminated YAML frontmatter.")
    if fence_char:
        raise ValueError("Unterminated fenced code block.")
    if comment:
        raise ValueError("Unterminated HTML comment.")
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mode", choices=LIMITS, required=True, help="Initial prose mode."
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument(
        "paths", nargs="+", help="UTF-8 files, or - for standard input."
    )
    args = parser.parse_args(argv)
    findings: list[Finding] = []
    for filename in args.paths:
        try:
            text = (
                sys.stdin.read()
                if filename == "-"
                else Path(filename).read_text(encoding="utf-8")
            )
            findings.extend(check_text(text, args.mode, filename))
        except (OSError, UnicodeError, ValueError) as error:
            print(f"{filename}: {error}", file=sys.stderr)
            return 2
    if args.format == "json":
        print(
            json.dumps(
                {
                    "scope": "approximate structural checks only",
                    "findings": [asdict(finding) for finding in findings],
                },
                indent=2,
            )
        )
    else:
        for finding in findings:
            print(f"{finding.file}:{finding.line}: {finding.rule}: {finding.message}")
        print(
            f"{len(findings)} mechanical finding(s); vocabulary and meaning are not checked."
        )
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
