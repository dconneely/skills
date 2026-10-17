#!/bin/sh

set -eu

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"

if command -v python3 >/dev/null 2>&1; then
    check "STE: structural checker regression tests" \
        python3 -B "$repo_dir/skills/writing-ste/scripts/test_ste_check.py"
else
    echo "SKIP: STE structural checker tests require optional Python 3"
fi

unit_finish
