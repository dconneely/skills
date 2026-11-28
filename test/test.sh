#!/bin/sh
#
# Runs every suite in test/, each in its own process, and fails if any does.
# A suite is a .sh file here other than this runner and the shared helper.

cd "$(dirname "$0")/.." || exit 1

failed=
for suite in test/*.sh; do
    case "$suite" in
        test/test.sh | test/common.sh) continue ;;
    esac
    echo "==== $suite"
    sh "$suite" || failed="$failed $suite"
done

echo "===="
if [ -n "$failed" ]; then
    echo "failed:$failed"
    exit 1
fi
echo "every suite passed"
