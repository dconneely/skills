#!/bin/sh

set -e

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"

review="$repo_dir/skills/skill-review/scripts/review_skill.sh"
fixture="$tmp/fixture"
tools="$tmp/tools"
mkdir -p "$fixture" "$tools"
printf '# Fixture\n' > "$fixture/SKILL.md"
echo '{}' > "$fixture/cspell.json"
printf 'MIT License\n' > "$fixture/LICENCE"
# Restrict tool discovery so the optional-tool-absent case works on any machine.
for tool in dirname basename mktemp rm find xargs grep head sed awk; do
    ln -s "$(command -v "$tool")" "$tools/$tool"
done
for tool in markdownlint shellcheck; do
    printf '#!/bin/sh\nexit 0\n' > "$tools/$tool"
    chmod +x "$tools/$tool"
done
run_review() {
    PATH="$tools" INTERNAL_MARKERS_REGEX="${test_markers:-}" SKILL_REVIEW_CONFIG='' \
        /bin/sh "$review" "$fixture" > "$tmp/review.log" 2>&1
}
check "skill review: optional tools absent still passes" run_review
check "skill review: missing spelling tool reported" grep -q 'cspell not installed' "$tmp/review.log"
printf '#!/bin/sh\nprintf "%%s\\n" "$@" > "$SPELL_ARGS"\nexit "$SPELL_STATUS"\n' > "$tools/cspell"
chmod +x "$tools/cspell"
export SPELL_ARGS="$tmp/spell-args" SPELL_STATUS=0
check "skill review: installed spelling tool succeeds" run_review
check "skill review: hidden directories included in spelling check" grep -qx -- --dot "$SPELL_ARGS"
SPELL_STATUS=1
if run_review; then
    check "skill review: spelling failures propagated" false
else
    check "skill review: spelling failures propagated" true
fi
SPELL_STATUS=0
test_markers=PRIVATE_FIXTURE_MARKER
echo PRIVATE_FIXTURE_MARKER >> "$fixture/SKILL.md"
if run_review; then
    check "skill review: configured private marker rejected" false
else
    check "skill review: configured private marker rejected" true
fi
test_markers=
check "skill review: blank marker regex does not match everything" run_review

unit_finish
