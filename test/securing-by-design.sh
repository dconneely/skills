#!/bin/sh

set -eu

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"

if command -v python3 >/dev/null 2>&1; then
    check "securing-by-design: threat model validator regression tests" \
        python3 -B "$repo_dir/skills/securing-by-design/scripts/check_threat_model_tests.py"
else
    echo "SKIP: threat model validator tests require optional Python 3"
fi

unit_finish
