#!/bin/sh
# Usage: rotate.sh DIR
# Delete archives older than 30 days, then compress and empty each DIR/*.log.
set -eu

dir=${1:?Usage: rotate.sh DIR}
find "$dir" -maxdepth 1 -type f -name '*.log.*.gz' -mtime +30 -exec rm {} +
for log in "$dir"/*.log; do
    [ -s "$log" ] || continue
    archive="$log.$(date +%Y-%m-%d).gz"
    if [ -e "$archive" ]; then
        echo "already rotated today: $log"
        continue
    fi
    # Under another name until it is tested, so that an interrupted run leaves no false archive
    if ! gzip -c "$log" > "$archive.part" || ! gzip -t < "$archive.part"; then
        rm -f "$archive.part"
        echo "failed: $log" >&2
        exit 1
    fi
    mv "$archive.part" "$archive"
    : > "$log"
    echo "rotated: $log"
done
