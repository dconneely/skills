#!/bin/sh

set -e

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"

review="$repo_dir/skills/reviewing-skills/scripts/review_skill.sh"
fixture="$tmp/fixture"
tools="$tmp/tools"
mkdir -p "$fixture" "$tools"
printf '# Fixture\n' > "$fixture/SKILL.md"
echo '{}' > "$fixture/cspell.json"
# Restrict tool discovery so the optional-tool-absent case works on any machine.
for tool in dirname basename mktemp rm find xargs grep head sed awk sh; do
    # Launch the original executable so Windows finds its adjacent runtime DLLs.
    printf '#!/bin/sh\nexec "%s" "$@"\n' "$(command -v "$tool")" > "$tools/$tool"
    chmod +x "$tools/$tool"
done
for tool in markdownlint-cli2 shellcheck; do
    printf '#!/bin/sh\nexit 0\n' > "$tools/$tool"
    chmod +x "$tools/$tool"
done
run_review() {
    PATH="$tools" INTERNAL_MARKERS_REGEX="${test_markers:-}" SKILL_REVIEW_CONFIG='' \
        /bin/sh "$review" "$fixture" > "$tmp/review.log" 2>&1
}
review_passes() {
    if run_review; then
        return 0
    fi
    cat "$tmp/review.log" >&2
    return 1
}
check "skill review: optional tools absent still passes" review_passes
check "skill review: missing spelling tool reported" grep -q 'cspell not installed' "$tmp/review.log"
printf '#!/bin/sh\nprintf "%%s\\n" "$@" > "$SPELL_ARGS"\nexit "$SPELL_STATUS"\n' > "$tools/cspell"
chmod +x "$tools/cspell"
export SPELL_ARGS="$tmp/spell-args" SPELL_STATUS=0
check "skill review: installed spelling tool succeeds" review_passes
check "skill review: hidden directories included in spelling check" grep -qx -- --dot "$SPELL_ARGS"
SPELL_STATUS=1
if run_review; then
    check "skill review: spelling failures propagated" false
else
    check "skill review: spelling failures propagated" true
fi
check "skill review: spelling failure reaches final report" \
    grep -q 'Some checks failed' "$tmp/review.log"
SPELL_STATUS=0
test_markers=PRIVATE_FIXTURE_MARKER
echo PRIVATE_FIXTURE_MARKER >> "$fixture/SKILL.md"
if run_review; then
    check "skill review: configured private marker rejected" false
else
    check "skill review: configured private marker rejected" true
fi
check "skill review: configured marker failure is reported" \
    grep -q 'Found organisation-specific markers' "$tmp/review.log"
test_markers=
check "skill review: blank marker regex does not match everything" review_passes

ln -s "$fixture" "$tmp/linked-fixture"
fixture="$tmp/linked-fixture"
SPELL_STATUS=1
if run_review; then
    check "skill review: installed symlink propagates lint failures" false
else
    check "skill review: installed symlink propagates lint failures" true
fi
check "skill review: installed symlink runs Markdown checks" grep -q '^--- markdownlint ---' "$tmp/review.log"
SPELL_STATUS=0
check "skill review: installed symlink passes with successful tools" review_passes

# A scaffold in templates/ is where the checklist puts it, not a misplaced doc
mkdir -p "$fixture/templates" "$fixture/notes"
printf '# Template\n' > "$fixture/templates/report.md"
check "skill review: Markdown in templates/ is not a layout failure" review_passes
printf '# Notes\n' > "$fixture/notes/context.md"
if run_review; then
    check "skill review: Markdown outside references/ and templates/ still fails" false
else
    check "skill review: Markdown outside references/ and templates/ still fails" true
fi
rm -r "$fixture/notes"

# Without markdownlint-cli2, a pinned one runs through npx; without either, the run fails
rm "$tools/markdownlint-cli2"
printf '#!/bin/sh\nprintf "%%s\\n" "$@" > "$NPX_ARGS"\nexit 0\n' > "$tools/npx"
chmod +x "$tools/npx"
export NPX_ARGS="$tmp/npx-args"
check "skill review: npx fallback passes" review_passes
check "skill review: npx fallback runs the pinned version" \
    grep -qx 'markdownlint-cli2@0.23.2' "$NPX_ARGS"
rm "$tools/npx"
if run_review; then
    check "skill review: missing markdownlint and npx fails" false
else
    check "skill review: missing markdownlint and npx fails" true
fi
check "skill review: missing markdownlint and npx is reported" \
    grep -q 'Markdown lint could not run' "$tmp/review.log"

unit_finish
