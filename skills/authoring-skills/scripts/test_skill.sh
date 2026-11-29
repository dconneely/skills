#!/bin/sh
# test_skill.sh - Smoke tests for the authoring-skills skill

set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "Checking optional tools..."
if command -v typos >/dev/null 2>&1; then
    echo "  typos: $(command -v typos)"
else
    echo "  typos: not found - spelling checks will be skipped"
fi

echo
echo "Smoke test: reviewing authoring-skills itself..."
"$SCRIPT_DIR/review_skill.sh" "$SKILL_DIR"
