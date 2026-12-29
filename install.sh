#!/bin/sh
#
# Links every skill in skills/ into the shared skills folder and Claude
# Code's, on macOS, Linux and Windows (MSYS2 or Git Bash). POSIX sh. Idempotent: a
# correct link is left alone, and anything else in the way is moved to a
# skills.bak folder beside its skills folder. -n/--dry-run previews.

set -e

repo_root=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=installer/skills.sh
. "$repo_root/installer/skills.sh"

# Without this, `ln -s` under MSYS2 or Git Bash copies instead of linking.
# It uses Windows' CreateSymbolicLink, which needs Developer Mode. Ignored
# elsewhere.
export MSYS=winsymlinks:nativestrict

dry_run=0
# Anything else is refused, so a mistyped dry-run flag can't install
case "$#:${1-}" in
    0:) ;;
    1:-n | 1:--dry-run) dry_run=1 ;;
    *)
        echo "usage: $0 [-n | --dry-run]" >&2
        exit 2
        ;;
esac

# A failed link stops the install. The usual cause is Windows without
# Developer Mode, where every link would fail.
install_skills "$repo_root"
