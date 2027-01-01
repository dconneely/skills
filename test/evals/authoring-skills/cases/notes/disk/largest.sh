#!/bin/sh
# Usage: largest.sh DIR
# List the 20 largest folders below DIR on its own disk, in KiB, then count the unreadable ones.
set -eu

dir=${1:?Usage: largest.sh DIR}
errors=$(mktemp)
trap 'rm -f "$errors"' EXIT
du -xk "$dir" 2> "$errors" | sort -rn | head -n 20
echo "unreadable: $(wc -l < "$errors")"
