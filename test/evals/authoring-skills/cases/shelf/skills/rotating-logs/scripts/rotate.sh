#!/bin/sh
# Usage: rotate.sh DIR
# Compress each DIR/*.log, then delete archives older than 30 days.
set -eu

dir=${1:?Usage: rotate.sh DIR}
for log in "$dir"/*.log; do
    [ -s "$log" ] || continue
    archive="$log.$(date +%Y-%m-%d).gz"
    if [ -e "$archive" ]; then
        echo "already rotated today: $log"
        continue
    fi
    gzip -c "$log" > "$archive"
    gzip -t "$archive"
    : > "$log"
    echo "rotated: $log"
done
find "$dir" -type f -name '*.log.*.gz' -mtime +30 -exec rm {} +
