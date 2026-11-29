#!/bin/sh
# test_skill.sh - Smoke tests for the authoring-skills skill

set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "Checking prerequisites..."

MISSING=0

if command -v shellcheck >/dev/null 2>&1; then
    echo "  shellcheck: $(command -v shellcheck)"
else
    echo "  shellcheck: NOT FOUND"
    MISSING=1
fi

for tool in cspell ruff; do
    if command -v "$tool" >/dev/null 2>&1; then
        echo "  $tool (optional): $(command -v "$tool")"
    else
        echo "  $tool (optional): not found - some checks will be skipped"
    fi
done

if [ "$MISSING" -ne 0 ]; then
    echo "Required prerequisites missing. See Prerequisites in SKILL.md."
    exit 1
fi

echo
echo "Smoke test: reviewing authoring-skills itself..."
"$SCRIPT_DIR/review_skill.sh" "$SKILL_DIR"
