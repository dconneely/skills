#!/bin/sh

set -eu

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"

if command -v python3 >/dev/null 2>&1; then
    check "writing-documentation: prose checker regression tests" \
        python3 -B "$repo_dir/skills/writing-documentation/scripts/prose_check_tests.py"
else
    echo "SKIP: prose checker tests require optional Python 3"
fi

unit_finish
