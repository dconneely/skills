#!/bin/sh

set -eu

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"

if command -v python3 >/dev/null 2>&1; then
    check "publish-to-github: settings comparison regression tests" \
        python3 -B "$repo_dir/skills/publish-to-github/scripts/check_github_settings_tests.py"
else
    echo "SKIP: settings comparison tests require optional Python 3"
fi

unit_finish
