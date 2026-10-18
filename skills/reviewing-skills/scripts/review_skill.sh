#!/bin/sh
# Run all automated linting checks on an agent skill directory.
set -eu

script_dir="$(cd "$(dirname "$0")" && pwd)"
skill_tool_dir="$(cd "$script_dir/.." && pwd)"
if [ -n "${SKILL_REVIEW_CONFIG:-}" ]; then
    # shellcheck disable=SC1090
    . "$SKILL_REVIEW_CONFIG"
fi
INTERNAL_MARKERS_REGEX=${INTERNAL_MARKERS_REGEX:-}

skill_dir="${1:?Usage: review_skill.sh <skill-directory>}"
skill_dir="$(cd "$skill_dir" && pwd -P)"
skill_name="$(basename "$skill_dir")"

failed=0
markdown_file_list=$(mktemp)
trap 'rm -f "$markdown_file_list"' EXIT HUP INT TERM

# Lists script files under $1, to depth 3, with any further find tests
# given after it.
find_scripts() {
    dir=$1
    shift
    find "$dir" -maxdepth 3 -type f \
        \( -name "*.sh" -o -name "*.py" -o -name "*.ps1" -o -name "*.cmd" -o -name "*.bat" -o -name "*.rb" \) \
        "$@"
}

collect_authored_markdown() {
    find "$skill_dir" -maxdepth 1 -type f -name "*.md" -print0
    if [ -d "$skill_dir/references" ]; then
        find "$skill_dir/references" -type f -name "*.md" -exec sh -c '
            for file do
                if grep -qx "ownership: authored" "$file"; then
                    printf "%s\0" "$file"
                fi
            done
        ' sh {} +
    fi
}

report_ambiguous_reference_markdown() {
    [ -d "$skill_dir/references" ] || return 0

    ambiguous=$(find "$skill_dir/references" -type f -name "*.md" -exec sh -c '
        for file do
            if ! grep -qx "ownership: authored" "$file" \
                && [ "$(sed -n "1p" "$file")" != "---" ]; then
                hint=$(grep -m 1 "^# " "$file" || sed -n "1p" "$file")
                printf "%s: %s\n" "$file" "$hint"
            fi
        done
    ' sh {} +)
    if [ -n "$ambiguous" ]; then
        printf '%s\n%s\n' \
            '  WARNING: unclassified reference Markdown (ask whether each file is authored or vendored):' \
            "$ambiguous"
    fi
}

check_layout() {
    echo "--- Layout checks ---"

    license_file=""
    for candidate in \
        LICENSE.txt LICENCE.txt LICENSE.html LICENCE.html \
        LICENSE.md LICENCE.md LICENSE LICENCE
    do
        if [ -f "$skill_dir/$candidate" ]; then
            license_file="$skill_dir/$candidate"
            break
        fi
    done
    # A licence file is optional; when one exists, prefer LICENCE with MIT text.
    if [ -n "$license_file" ]; then
        license_basename=$(basename "$license_file")
        case "$license_basename" in
            LICENCE|LICENCE.txt|LICENCE.md|LICENCE.html) : ;;
            *)
                echo "  WARNING: Prefer using LICENCE as the filename."
                ;;
        esac
        if ! grep -Eq 'MIT License|Permission is hereby granted, free of charge' "$license_file"; then
            echo "  WARNING: MIT licence text is preferred, but other licences are allowed."
        fi
    fi

    exec_scripts_outside=$(find_scripts "$skill_dir" -perm -111 ! -path "$skill_dir/scripts/*")
    if [ -n "$exec_scripts_outside" ]; then
        printf '  Executable scripts outside scripts/ (move these into scripts/):\n%s\n' "$exec_scripts_outside"
        failed=1
    fi

    # Markdown under templates/ is a scaffold the agent fills in, not context to read, so it
    # belongs there (see the Naming and Structure checklist in SKILL.md).
    docs_outside=$(find "$skill_dir" -maxdepth 4 -type f -name "*.md" \
        ! -path "$skill_dir/references/*" ! -path "$skill_dir/templates/*" \
        ! -name "SKILL.md" ! -name "README.md" \
        ! -name "LICENCE.md" ! -name "LICENSE.md")
    if [ -n "$docs_outside" ]; then
        printf '  Context docs outside references/ (move these into references/):\n%s\n' "$docs_outside"
        failed=1
    fi

    static_outside=$(find "$skill_dir" -maxdepth 4 -type f \
        \( -name "*.png" -o -name "*.jpg" -o -name "*.jpeg" -o -name "*.gif" -o -name "*.svg" -o -name "*.pdf" -o -name "*.pptx" -o -name "*.ttf" -o -name "*.otf" \) \
        ! -path "$skill_dir/assets/*")
    if [ -n "$static_outside" ]; then
        printf '  Static files outside assets/ (move these into assets/):\n%s\n' "$static_outside"
        failed=1
    fi
}

check_config_template() {
    if [ ! -f "$skill_dir/config.sh" ]; then
        return
    fi

    echo "--- Config template ---"
    template_failed=0
    template_file="$skill_dir/templates/config.template.sh"

    if [ ! -f "$template_file" ]; then
        echo "  Missing required file: templates/config.template.sh"
        failed=1 template_failed=1
        return
    fi

    if [ -f "$skill_dir/config.template.sh" ]; then
        echo "  config.template.sh found at skill root (it belongs in templates/)."
        failed=1 template_failed=1
    fi

    # templates/config.template.sh must keep all assignments blank.
    non_empty_template_values=$(awk -F= '
        /^[A-Z_][A-Z0-9_]*=/ {
            v=$2
            gsub(/[[:space:]]/, "", v)
            if (v != "\"\"" && v != "\047\047") print NR ":" $0
        }
    ' "$template_file")
    if [ -n "$non_empty_template_values" ]; then
        printf '  Non-empty values found in templates/config.template.sh:\n%s\n' "$non_empty_template_values"
        failed=1 template_failed=1
    fi

    # Keep templates generic - no organisation-specific markers.
    template_internal_hits=
    if [ -n "$INTERNAL_MARKERS_REGEX" ]; then
        template_internal_hits=$(grep -En "$INTERNAL_MARKERS_REGEX" "$template_file" || true)
    fi
    if [ -n "$template_internal_hits" ]; then
        printf '  Organisation-specific markers found in templates/config.template.sh:\n%s\n' "$template_internal_hits"
        failed=1 template_failed=1
    fi

    # Require meaningful guidance comments.
    assignment_count=$(grep -Ec '^[A-Z_][A-Z0-9_]*=' "$template_file" || true)
    comment_count=$(grep -Ec '^#' "$template_file" || true)
    if [ "$assignment_count" -gt 0 ] && [ "$comment_count" -lt "$assignment_count" ]; then
        echo "  templates/config.template.sh needs more explanatory comments."
        failed=1 template_failed=1
    fi

    if [ "$template_failed" -eq 0 ]; then
        echo "  Passed (template exists, values are blank, comments are present)."
    fi
}

echo "=== Linting skill: $skill_name ==="

# markdownlint-cli2 — the shared config is the base; markdownlint-cli2 finds a
# skill's own .markdownlint.json itself and applies it on top. `--` makes it
# take the paths literally rather than as globs.
collect_authored_markdown > "$markdown_file_list"
if [ -s "$markdown_file_list" ]; then
    echo "--- markdownlint ---"
    # Without an installed markdownlint-cli2, run a pinned one through npx. The version matches
    # the markdownlint hook in this repository's .pre-commit-config.yaml; keep the two in sync.
    if command -v markdownlint-cli2 >/dev/null 2>&1; then
        markdownlint="markdownlint-cli2"
    elif command -v npx >/dev/null 2>&1; then
        echo "  markdownlint-cli2 not installed; running markdownlint-cli2@0.23.2 through npx."
        markdownlint="npx --yes markdownlint-cli2@0.23.2"
    else
        markdownlint=""
        echo "  markdownlint-cli2 and npx not installed; Markdown lint could not run."
        failed=1
    fi
    if [ -n "$markdownlint" ]; then
        # shellcheck disable=SC2086 # split "npx --yes ..." into its words
        xargs -0 $markdownlint --config "$skill_tool_dir/assets/.markdownlint.json" -- \
            < "$markdown_file_list" || failed=1
    fi
fi

# CSpell — spell-check authored Markdown with the skill-specific dictionary
if [ -s "$markdown_file_list" ] && command -v cspell >/dev/null 2>&1; then
    echo "--- cspell ---"
    xargs -0 cspell lint --dot --no-progress \
        --config "$skill_dir/cspell.json" < "$markdown_file_list" || failed=1
elif [ -s "$markdown_file_list" ]; then
    echo "  cspell not installed; spelling checks skipped."
fi

echo "--- Markdown ownership ---"
report_ambiguous_reference_markdown

# ShellCheck
if find "$skill_dir" -maxdepth 3 -name "*.sh" -type f | grep -q .; then
    echo "--- ShellCheck ---"
    # shellcheck disable=SC2016
    find "$skill_dir" -maxdepth 3 -name "*.sh" -type f -print0 | xargs -0 shellcheck -x || failed=1
fi

# Executable bit check
if [ -d "$skill_dir/scripts" ]; then
    echo "--- Executable bit ---"
    non_exec=$(find_scripts "$skill_dir/scripts" \
        | while IFS= read -r f; do [ -x "$f" ] || printf '%s\n' "$f"; done)
    if [ -n "$non_exec" ]; then
        printf '  NOT executable:\n%s\n' "$non_exec"
        failed=1
    fi
fi

# Ruff (Python)
if find "$skill_dir" -maxdepth 3 -name "*.py" -type f | grep -q .; then
    if command -v ruff >/dev/null 2>&1; then
        echo "--- ruff ---"
        find "$skill_dir" -maxdepth 3 -name "*.py" -type f -print0 |
            xargs -0 ruff check --no-cache || failed=1
    else
        echo "  ruff not installed; Python checks skipped."
    fi
fi

check_config_template
check_layout

# Heuristic scan for hardcoded identifiers (informational only)
echo "--- Heuristic scan ---"
ticket_hits=$(grep -rEn '[A-Z]{2,10}-[0-9]{3,}' "$skill_dir" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null \
    | grep -vE 'XXXX|<KEY>' || true)
id_hits=$(grep -rEn '[0-9]{7,}' "$skill_dir" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null \
    | grep -vE '^[^:]+:[0-9]+:sourceURL:' || true)
absolute_path_hits=$(grep -rEn '(^|[^[:alnum:]_])(~\/|\/(Users|home)\/)' "$skill_dir" \
    --include='*.md' --include='*.sh' --include='*.py' --include='*.json' 2>/dev/null \
    | grep -vE '```|example|Example|README' \
    | grep -vE '~\/\.(agents|claude|copilot|gemini)' \
    | grep -vE '/references/agent-skills\.instructions\.md:' || true)
git_workflow_hits=$(grep -rEn '\bgit[[:space:]]+(commit|push)\b' "$skill_dir" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null || true)

if [ -n "$ticket_hits" ]; then
    printf '  WARNING: possible hardcoded ticket keys:\n%s\n' "$ticket_hits" | head -5
fi
if [ -n "$id_hits" ]; then
    printf '  WARNING: long numeric literals (possible hardcoded IDs):\n%s\n' "$id_hits" | head -5
fi
if [ -n "$absolute_path_hits" ]; then
    printf '  WARNING: possible absolute paths:\n%s\n' "$absolute_path_hits" | head -5
fi
if [ -n "$git_workflow_hits" ]; then
    printf '  WARNING: possible commit/push instructions:\n%s\n' "$git_workflow_hits" | head -5
fi
[ -z "$ticket_hits" ] && [ -z "$id_hits" ] && [ -z "$absolute_path_hits" ] && [ -z "$git_workflow_hits" ] && echo "  No obvious issues found."
echo "  Note: manual review for PII, secrets, and reputational risk required."
echo "  See SKILL.md for the full checklist."

# Organisation-specific marker isolation check (must stay in config.sh)
echo "--- Internal marker isolation ---"
internal_hits=
if [ -n "$INTERNAL_MARKERS_REGEX" ]; then
    internal_hits=$(grep -rEn "$INTERNAL_MARKERS_REGEX" "$skill_dir" \
    --include='*.md' --include='*.sh' --include='*.py' --include='*.json' \
        --exclude='config.sh' || true)
fi
if [ -n "$internal_hits" ]; then
    printf '  Found organisation-specific markers outside config.sh:\n%s\n' "$internal_hits" | head -5
    failed=1
else
    echo "  Passed (no organisation-specific markers outside config.sh)."
fi

# Report generated cache directories and OS artefact files (report-only mode;
# no file changes). Recurse through the whole skill directory, not just the
# top level, since caches can appear under scripts/ or other subdirectories.
echo "--- Cache directories ---"
cache_dirs=$(find "$skill_dir" -type d \( -name "__pycache__" -o -name ".ruff_cache" \))
cache_files=$(find "$skill_dir" -type f -name ".DS_Store")
cache_hits=$(printf '%s\n%s' "$cache_dirs" "$cache_files" | sed '/^$/d')
if [ -n "$cache_hits" ]; then
    printf '  Found generated cache directories/files (manual cleanup required):\n%s\n' "$cache_hits"
else
    echo "  No cache directories or artefact files found."
fi

echo ""
if [ "$failed" -eq 0 ]; then
    echo "=== All checks passed ==="
else
    echo "=== Some checks failed ==="
    exit 1
fi
