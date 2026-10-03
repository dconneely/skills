#!/bin/sh
# Run all automated linting checks on an agent skill directory.
set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_TOOL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
if [ -n "${SKILL_REVIEW_CONFIG:-}" ]; then
    # shellcheck disable=SC1090
    . "$SKILL_REVIEW_CONFIG"
fi
INTERNAL_MARKERS_REGEX=${INTERNAL_MARKERS_REGEX:-}

SKILL_DIR="${1:?Usage: review_skill.sh <skill-directory>}"
SKILL_DIR="$(cd "$SKILL_DIR" && pwd -P)"
SKILL_NAME="$(basename "$SKILL_DIR")"

FAILED=0
MARKDOWN_FILE_LIST=$(mktemp)
trap 'rm -f "$MARKDOWN_FILE_LIST"' EXIT HUP INT TERM

collect_authored_markdown() {
    find "$SKILL_DIR" -maxdepth 1 -type f -name "*.md" -print0
    if [ -d "$SKILL_DIR/references" ]; then
        find "$SKILL_DIR/references" -type f -name "*.md" -exec sh -c '
            for file do
                if grep -qx "ownership: authored" "$file"; then
                    printf "%s\0" "$file"
                fi
            done
        ' sh {} +
    fi
}

report_ambiguous_reference_markdown() {
    [ -d "$SKILL_DIR/references" ] || return 0

    AMBIGUOUS=$(find "$SKILL_DIR/references" -type f -name "*.md" -exec sh -c '
        for file do
            if ! grep -qx "ownership: authored" "$file" \
                && [ "$(sed -n "1p" "$file")" != "---" ]; then
                hint=$(grep -m 1 "^# " "$file" || sed -n "1p" "$file")
                printf "%s: %s\n" "$file" "$hint"
            fi
        done
    ' sh {} +)
    if [ -n "$AMBIGUOUS" ]; then
        printf '%s\n%s\n' \
            '  WARNING: unclassified reference Markdown (ask whether each file is authored or vendored):' \
            "$AMBIGUOUS"
    fi
}

check_layout() {
    echo "--- Layout checks ---"

    LICENSE_FILE=""
    for candidate in \
        LICENSE.txt LICENCE.txt LICENSE.html LICENCE.html \
        LICENSE.md LICENCE.md LICENSE LICENCE
    do
        if [ -f "$SKILL_DIR/$candidate" ]; then
            LICENSE_FILE="$SKILL_DIR/$candidate"
            break
        fi
    done
    # A license file is optional; when one exists, prefer LICENCE with MIT text.
    if [ -n "$LICENSE_FILE" ]; then
        LICENSE_BASENAME=$(basename "$LICENSE_FILE")
        case "$LICENSE_BASENAME" in
            LICENCE|LICENCE.txt|LICENCE.md|LICENCE.html) : ;;
            *)
                echo "  WARNING: Prefer using LICENCE as the filename."
                ;;
        esac
        if ! grep -Eq 'MIT License|Permission is hereby granted, free of charge' "$LICENSE_FILE"; then
            echo "  WARNING: MIT license text is preferred, but other licenses are allowed."
        fi
    fi

    EXEC_SCRIPTS_OUTSIDE=$(find "$SKILL_DIR" -maxdepth 3 -type f -perm -111 \
        \( -name "*.sh" -o -name "*.py" -o -name "*.ps1" -o -name "*.cmd" -o -name "*.bat" -o -name "*.rb" \) \
        ! -path "$SKILL_DIR/scripts/*")
    if [ -n "$EXEC_SCRIPTS_OUTSIDE" ]; then
        printf '  Executable scripts outside scripts/ (move these into scripts/):\n%s\n' "$EXEC_SCRIPTS_OUTSIDE"
        FAILED=1
    fi

    DOCS_OUTSIDE=$(find "$SKILL_DIR" -maxdepth 4 -type f -name "*.md" \
        ! -path "$SKILL_DIR/references/*" ! -name "SKILL.md" ! -name "README.md" \
        ! -name "LICENCE.md" ! -name "LICENSE.md")
    if [ -n "$DOCS_OUTSIDE" ]; then
        printf '  Context docs outside references/ (move these into references/):\n%s\n' "$DOCS_OUTSIDE"
        FAILED=1
    fi

    STATIC_OUTSIDE=$(find "$SKILL_DIR" -maxdepth 4 -type f \
        \( -name "*.png" -o -name "*.jpg" -o -name "*.jpeg" -o -name "*.gif" -o -name "*.svg" -o -name "*.pdf" -o -name "*.pptx" -o -name "*.ttf" -o -name "*.otf" \) \
        ! -path "$SKILL_DIR/assets/*")
    if [ -n "$STATIC_OUTSIDE" ]; then
        printf '  Static files outside assets/ (move these into assets/):\n%s\n' "$STATIC_OUTSIDE"
        FAILED=1
    fi
}

check_config_template() {
    if [ ! -f "$SKILL_DIR/config.sh" ]; then
        return
    fi

    echo "--- Config template ---"
    TEMPLATE_FAILED=0
    TEMPLATE_FILE="$SKILL_DIR/templates/config.template.sh"

    if [ ! -f "$TEMPLATE_FILE" ]; then
        echo "  Missing required file: templates/config.template.sh"
        FAILED=1 TEMPLATE_FAILED=1
        return
    fi

    if [ -f "$SKILL_DIR/config.template.sh" ]; then
        echo "  Legacy config.template.sh found at skill root (move it to templates/)."
        FAILED=1 TEMPLATE_FAILED=1
    fi

    # templates/config.template.sh must keep all assignments blank.
    NON_EMPTY_TEMPLATE_VALUES=$(awk -F= '
        /^[A-Z_][A-Z0-9_]*=/ {
            v=$2
            gsub(/[[:space:]]/, "", v)
            if (v != "\"\"" && v != "\047\047") print NR ":" $0
        }
    ' "$TEMPLATE_FILE")
    if [ -n "$NON_EMPTY_TEMPLATE_VALUES" ]; then
        printf '  Non-empty values found in templates/config.template.sh:\n%s\n' "$NON_EMPTY_TEMPLATE_VALUES"
        FAILED=1 TEMPLATE_FAILED=1
    fi

    # Keep templates generic - no organisation-specific markers.
    TEMPLATE_INTERNAL_HITS=
    if [ -n "$INTERNAL_MARKERS_REGEX" ]; then
        TEMPLATE_INTERNAL_HITS=$(grep -En "$INTERNAL_MARKERS_REGEX" "$TEMPLATE_FILE" || true)
    fi
    if [ -n "$TEMPLATE_INTERNAL_HITS" ]; then
        printf '  Organisation-specific markers found in templates/config.template.sh:\n%s\n' "$TEMPLATE_INTERNAL_HITS"
        FAILED=1 TEMPLATE_FAILED=1
    fi

    # Require meaningful guidance comments.
    ASSIGNMENT_COUNT=$(grep -Ec '^[A-Z_][A-Z0-9_]*=' "$TEMPLATE_FILE" || true)
    COMMENT_COUNT=$(grep -Ec '^#' "$TEMPLATE_FILE" || true)
    if [ "$ASSIGNMENT_COUNT" -gt 0 ] && [ "$COMMENT_COUNT" -lt "$ASSIGNMENT_COUNT" ]; then
        echo "  templates/config.template.sh needs more explanatory comments."
        FAILED=1 TEMPLATE_FAILED=1
    fi

    if [ "$TEMPLATE_FAILED" -eq 0 ]; then
        echo "  Passed (template exists, values are blank, comments are present)."
    fi
}

echo "=== Linting skill: $SKILL_NAME ==="

# markdownlint-cli2 — the shared config is the base; markdownlint-cli2 finds a
# skill's own .markdownlint.json itself and applies it on top. `--` makes it
# take the paths literally rather than as globs.
collect_authored_markdown > "$MARKDOWN_FILE_LIST"
if [ -s "$MARKDOWN_FILE_LIST" ]; then
    echo "--- markdownlint ---"
    xargs -0 markdownlint-cli2 --config "$SKILL_TOOL_DIR/assets/.markdownlint.json" -- \
        < "$MARKDOWN_FILE_LIST" || FAILED=1
fi

# cspell — spell-check authored Markdown with the skill-specific dictionary
if [ -s "$MARKDOWN_FILE_LIST" ] && command -v cspell >/dev/null 2>&1; then
    echo "--- cspell ---"
    xargs -0 cspell lint --dot --no-progress \
        --config "$SKILL_DIR/cspell.json" < "$MARKDOWN_FILE_LIST" || FAILED=1
elif [ -s "$MARKDOWN_FILE_LIST" ]; then
    echo "  cspell not installed; spelling checks skipped."
fi

echo "--- Markdown ownership ---"
report_ambiguous_reference_markdown

# ShellCheck
if find "$SKILL_DIR" -maxdepth 3 -name "*.sh" -type f | grep -q .; then
    echo "--- ShellCheck ---"
    # shellcheck disable=SC2016
    find "$SKILL_DIR" -maxdepth 3 -name "*.sh" -type f -print0 | xargs -0 shellcheck -x || FAILED=1
fi

# Executable bit check
if [ -d "$SKILL_DIR/scripts" ]; then
    echo "--- Executable bit ---"
    NON_EXEC=$(find "$SKILL_DIR/scripts" -maxdepth 3 -type f \
        \( -name "*.sh" -o -name "*.py" -o -name "*.ps1" -o -name "*.cmd" -o -name "*.bat" -o -name "*.rb" \) \
        | while IFS= read -r f; do [ -x "$f" ] || printf '%s\n' "$f"; done)
    if [ -n "$NON_EXEC" ]; then
        printf '  NOT executable:\n%s\n' "$NON_EXEC"
        FAILED=1
    fi
fi

# ruff (Python)
if find "$SKILL_DIR" -maxdepth 3 -name "*.py" -type f | grep -q .; then
    if command -v ruff >/dev/null 2>&1; then
        echo "--- ruff ---"
        find "$SKILL_DIR" -maxdepth 3 -name "*.py" -type f -print0 |
            xargs -0 ruff check --no-cache || FAILED=1
    else
        echo "  ruff not installed; Python checks skipped."
    fi
fi

check_config_template
check_layout

# Heuristic scan for hardcoded identifiers (informational only)
echo "--- Heuristic scan ---"
TICKET_HITS=$(grep -rEn '[A-Z]{2,10}-[0-9]{3,}' "$SKILL_DIR" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null \
    | grep -vE 'XXXX|<KEY>' || true)
ID_HITS=$(grep -rEn '[0-9]{7,}' "$SKILL_DIR" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null \
    | grep -vE '^[^:]+:[0-9]+:sourceURL:' || true)
ABSOLUTE_PATH_HITS=$(grep -rEn '(^|[^[:alnum:]_])(~\/|\/(Users|home)\/)' "$SKILL_DIR" \
    --include='*.md' --include='*.sh' --include='*.py' --include='*.json' 2>/dev/null \
    | grep -vE '```|example|Example|README' \
    | grep -vE '~\/\.(agents|claude|copilot|gemini)' \
    | grep -vE '/references/agent-skills\.instructions\.md:' || true)
GIT_WORKFLOW_HITS=$(grep -rEn '\bgit[[:space:]]+(commit|push)\b' "$SKILL_DIR" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null || true)

if [ -n "$TICKET_HITS" ]; then
    printf '  WARNING: possible hardcoded ticket keys:\n%s\n' "$TICKET_HITS" | head -5
fi
if [ -n "$ID_HITS" ]; then
    printf '  WARNING: long numeric literals (possible hardcoded IDs):\n%s\n' "$ID_HITS" | head -5
fi
if [ -n "$ABSOLUTE_PATH_HITS" ]; then
    printf '  WARNING: possible absolute paths:\n%s\n' "$ABSOLUTE_PATH_HITS" | head -5
fi
if [ -n "$GIT_WORKFLOW_HITS" ]; then
    printf '  WARNING: possible commit/push instructions:\n%s\n' "$GIT_WORKFLOW_HITS" | head -5
fi
[ -z "$TICKET_HITS" ] && [ -z "$ID_HITS" ] && [ -z "$ABSOLUTE_PATH_HITS" ] && [ -z "$GIT_WORKFLOW_HITS" ] && echo "  No obvious issues found."
echo "  Note: manual review for PII, secrets, and reputational risk required."
echo "  See SKILL.md for the full checklist."

# Organisation-specific marker isolation check (must stay in config.sh)
echo "--- Internal marker isolation ---"
INTERNAL_HITS=
if [ -n "$INTERNAL_MARKERS_REGEX" ]; then
    INTERNAL_HITS=$(grep -rEn "$INTERNAL_MARKERS_REGEX" "$SKILL_DIR" \
    --include='*.md' --include='*.sh' --include='*.py' --include='*.json' \
        --exclude='config.sh' || true)
fi
if [ -n "$INTERNAL_HITS" ]; then
    printf '  Found organisation-specific markers outside config.sh:\n%s\n' "$INTERNAL_HITS" | head -5
    FAILED=1
else
    echo "  Passed (no organisation-specific markers outside config.sh)."
fi

# Report generated cache directories and OS artefact files (report-only mode;
# no file changes). Recurse through the whole skill directory, not just the
# top level, since caches can appear under scripts/ or other subdirectories.
echo "--- Cache directories ---"
CACHE_DIRS=$(find "$SKILL_DIR" -type d \( -name "__pycache__" -o -name ".ruff_cache" \))
CACHE_FILES=$(find "$SKILL_DIR" -type f -name ".DS_Store")
CACHE_HITS=$(printf '%s\n%s' "$CACHE_DIRS" "$CACHE_FILES" | sed '/^$/d')
if [ -n "$CACHE_HITS" ]; then
    printf '  Found generated cache directories/files (manual cleanup required):\n%s\n' "$CACHE_HITS"
else
    echo "  No cache directories or artefact files found."
fi

echo ""
if [ "$FAILED" -eq 0 ]; then
    echo "=== All checks passed ==="
else
    echo "=== Some checks failed ==="
    exit 1
fi
