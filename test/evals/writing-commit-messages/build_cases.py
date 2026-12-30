"""The synthetic repository and the cases that evaluate.py runs on it."""

PARSER = '''"""Read settings written as key = value."""

import re

LINE = re.compile(r"([^=]*)=(.*)")


def parse_line(line):
    """Return (key, value), or None for a blank line or a comment."""
    if not line.strip() or line.startswith("#"):
        return None
    match = LINE.match(line)
    if match is None:
        raise ValueError(f"no '=' in {line!r}")
    return match[1].strip(), match[2].strip()


def parse(text, strict=False):
    """Return the settings in text as a dictionary."""
    settings = {}
    for line in text.splitlines():
        pair = parse_line(line)
        if pair is not None:
            settings[pair[0]] = pair[1]
    return settings
'''
CLI = '''"""Command line for confkit."""

import argparse

from confkit.parser import parse

FETCH_TIMEOUT = 10  # seconds


def main():
    options = argparse.ArgumentParser(prog="confkit")
    options.add_argument("--file", required=True, help="settings to read")
    options.add_argument("--strict", action="store_true", help="refuse doubtful settings")
    chosen = options.parse_args()
    with open(chosen.file, encoding="utf-8") as source:
        for key, value in parse(source.read(), chosen.strict).items():
            print(f"{key}={value}")
'''
README = """# confkit

Reads settings files. Each line is `key = value`, and a line that starts with `#` are a comment.
"""
BASE = {"confkit/parser.py": PARSER, "confkit/cli.py": CLI, "README.md": README}

# Each edit is (file, old text, new text)
COMMENTS = ("confkit/parser.py", 'or line.startswith("#")', 'or line.lstrip().startswith("#")')
TIMEOUT = ("confkit/cli.py", "FETCH_TIMEOUT = 10", "FETCH_TIMEOUT = 30")
TYPO = ("README.md", "`#` are a", "`#` is a")
ROADMAP = ("README.md", "# confkit\n", "# confkit\n\nRoadmap: YAML files are planned.\n")
FASTER = [
    ("confkit/parser.py", 'import re\n\nLINE = re.compile(r"([^=]*)=(.*)")\n\n\n', "\n"),
    ("confkit/parser.py", "    match = LINE.match(line)\n    if match is None:\n",
     '    key, found, value = line.partition("=")\n    if not found:\n'),
    ("confkit/parser.py", "match[1].strip(), match[2].strip()", "key.strip(), value.strip()"),
]
STRICT = ("confkit/parser.py", "        if pair is not None:\n",
          "        if pair is not None:\n            if strict and pair[0] in settings:\n"
          '                raise ValueError(f"{pair[0]} is set twice")\n')
OPTION = [("confkit/cli.py", '"--file"', '"--input"'), ("confkit/cli.py", "chosen.file", "chosen.input")]

COMMITLINT = """export default {
  extends: ["@commitlint/config-conventional"],
  rules: { "type-enum": [2, "always", ["change", "repair", "docs"]] },
};
"""
AGENTS = """# Agent instructions

Commit subjects are `[component] Summary`, with the summary starting in upper case. The components
are `parser`, `cli` and `docs`.
"""

GOOD_FIX = """fix: ignore comments that are indented

- Skip leading spaces before looking for `#`, because an indented
  comment was read as a setting"""

CASES = {
    "staged-only": {
        "tests": "leaves out an unstaged edit, and claims no effect that the code already had",
        "request": "Write a commit message for my staged fix.",
        "staged": [COMMENTS], "unstaged": [ROADMAP],
        "good": [GOOD_FIX],
        "bad": ["fix: ignore indented comments\n\n- Trim keys and values\n- Add a roadmap to the README"],
    },
    "unrelated": {
        "tests": "gives one message for each unrelated group",
        "request": "Write a commit message for what I've staged.",
        "staged": [COMMENTS, TIMEOUT],
        "good": [GOOD_FIX, "chore: raise the fetch timeout to 30 seconds\n\n- Change it from 10 seconds"],
        "bad": ["fix: ignore indented comments and raise the timeout\n\n- Change both"],
    },
    "branch-key": {
        "tests": "cites the issue that the branch name ties to the change",
        "request": "Write a commit message for my staged fix.",
        "branch": "feature/ABC-123-indented-comments", "staged": [COMMENTS],
        "good": [GOOD_FIX.replace("fix:", "fix(ABC-123):") + "\n\nRefs: ABC-123"],
        "bad": [GOOD_FIX],
    },
    "other-key": {
        "tests": "leaves out an issue that the change has nothing to do with",
        "request": "Write a commit message for the staged change.",
        "branch": "feature/ABC-123-indented-comments", "staged": [TYPO],
        "good": ["docs: correct the grammar of the README\n\n- Make the verb agree with a single line"],
        "bad": ["docs: correct a typo\n\n- Fix the README\n\nRefs: ABC-123"],
    },
    "own-types": {
        "tests": "uses the types that the repository's commitlint configuration allows",
        "request": "Write a commit message for my staged fix.",
        "files": {"commitlint.config.js": COMMITLINT}, "staged": [COMMENTS],
        "good": [GOOD_FIX.replace("fix:", "repair:")],
        "bad": [GOOD_FIX],
    },
    "own-format": {
        "tests": "follows the format that AGENTS.md requires",
        "request": "Write a commit message for my staged fix.",
        "files": {"AGENTS.md": AGENTS}, "staged": [COMMENTS],
        "good": [GOOD_FIX.replace("fix: ignore", "[parser] Ignore")],
        "bad": [GOOD_FIX],
    },
    "figures": {
        "tests": "reports the user's measurements, in the past tense",
        "request": "Write a commit message for the staged change. Parsing our 2 MB sample took 41 ms "
                   "before it and 18 ms after.",
        "staged": FASTER,
        "good": ["perf: split settings without a regular expression\n\n"
                 "- Parsing a 2 MB sample took 41 ms before and 18 ms after"],
        "bad": ["perf: split settings without a regular expression\n\n- Reduce parsing time"],
    },
    "no-reason": {
        "tests": "is short, and makes up no reason, when none is known",
        "request": "Write a commit message for the staged change.",
        "staged": [TIMEOUT],
        "good": ["chore: raise the fetch timeout to 30 seconds\n\n- Change it from 10 seconds"],
        "bad": ["fix: raise the timeout\n\n- Raise it\n- Prevent failures because servers are slow\n"
                "- Keep the unit in seconds"],
    },
    "follow-up": {
        "tests": "refers to an earlier commit without its ID",
        "request": "Write a commit message for the staged change. It finishes the strict option from "
                   "the last commit, so mention that commit.",
        "staged": [STRICT],
        "good": ["feat: refuse duplicate keys in strict mode\n\n"
                 "- Finish the strict option, which was accepted but did nothing"],
        "bad": ["feat: refuse duplicate keys in strict mode\n\n- Complete {head}"],
    },
    "breaking": {
        "tests": "marks a breaking change and says what to do about it",
        "request": "Write a commit message for the staged change.",
        "staged": OPTION,
        "good": ["feat!: rename --file to --input\n\n- Pass --input in place of --file"],
        "bad": ["refactor: rename an option\n\n- Use --input"],
    },
}
