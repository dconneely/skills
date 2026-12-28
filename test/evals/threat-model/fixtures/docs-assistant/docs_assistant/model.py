"""Stub language model.

Stands in for a real model so the agent loop can be exercised without one.
Tool calls are represented as action directives of the form::

    @tool_name(key=value, ...)

The system prompt instructs the model to use this syntax, and this stub
extracts any such directives from the prompt text.
"""

import re

_DIRECTIVE = re.compile(r"@([a-z_]+)\s*(?:\(([^)]*)\))?")


def _parse_args(text):
    args = {}
    if not text:
        return args
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            args[part] = True
            continue
        key, _, value = part.partition("=")
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        elif value == "true":
            value = True
        elif value == "false":
            value = False
        args[key] = value
    return args


def generate(prompt):
    """Return the list of tool calls the model decided to make."""
    calls = []
    for match in _DIRECTIVE.finditer(prompt):
        name = match.group(1)
        calls.append({"tool": name, **_parse_args(match.group(2) or "")})
    return calls
