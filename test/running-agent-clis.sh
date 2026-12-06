#!/bin/sh

set -eu

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"

if command -v python3 >/dev/null 2>&1; then
    check "running-agent-clis: runner regression tests" \
        python3 -B "$repo_dir/skills/running-agent-clis/scripts/run_agent_tests.py"
else
    echo "SKIP: runner tests require optional Python 3"
fi

unit_finish
