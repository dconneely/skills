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
work_dir=$(mktemp -d)
trap 'rm -rf "$work_dir"' EXIT HUP INT TERM
markdown_file_list="$work_dir/markdown"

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
    # belongs there (see Files and Layout in SKILL.md).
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

# Prints SKILL.md's top-level frontmatter keys as "key<TAB>value", with block
# scalars (>- and |) and continuation lines joined by single spaces and outer
# quotes removed, then "BODY<TAB>lines<TAB>characters" for the rest of the file.
# Prints "NO-FRONTMATTER" or "UNCLOSED-FRONTMATTER" instead when either applies.
parse_skill_md() {
    awk '
        function flush() {
            if (key == "") return
            v = val
            first = substr(v, 1, 1)
            if (length(v) >= 2 && (first == q || first == "\"") && substr(v, length(v)) == first)
                v = substr(v, 2, length(v) - 2)
            printf "%s\t%s\n", key, v
            key = ""
        }
        BEGIN { q = sprintf("%c", 39) }
        NR == 1 { if ($0 != "---") { print "NO-FRONTMATTER"; done = 1; exit } next }
        state == "body" { lines++; chars += length($0) + 1; next }
        /^---[ \t]*$/ { flush(); state = "body"; next }
        /^[A-Za-z][A-Za-z0-9_-]*:/ {
            flush()
            key = substr($0, 1, index($0, ":") - 1)
            val = substr($0, index($0, ":") + 1)
            sub(/^[ \t]+/, "", val)
            sub(/[ \t]+$/, "", val)
            if (val ~ /^[>|][-+]?$/) val = ""
            next
        }
        /^[ \t]/ && key != "" {
            line = $0
            sub(/^[ \t]+/, "", line)
            if (line != "") val = (val == "" ? line : val " " line)
        }
        END {
            if (done) exit
            if (state != "body") { flush(); print "UNCLOSED-FRONTMATTER"; exit }
            printf "BODY\t%d\t%d\n", lines, chars
        }
    ' "$1"
}

# The limits are the Agent Skills specification's (agentskills.io); the size
# warnings are its advice to keep SKILL.md under 500 lines and about 5,000
# tokens, estimated here as four characters a token.
check_frontmatter() {
    echo "--- Frontmatter ---"
    frontmatter_failed=0
    if [ ! -f "$skill_dir/SKILL.md" ]; then
        echo "  Missing required file: SKILL.md"
        failed=1
        return
    fi
    parse_skill_md "$skill_dir/SKILL.md" > "$work_dir/frontmatter"
    if grep -qx -e NO-FRONTMATTER -e UNCLOSED-FRONTMATTER "$work_dir/frontmatter"; then
        echo "  SKILL.md must start with YAML frontmatter between two --- lines."
        failed=1
        return
    fi
    name="" description="" has_name=0 has_description=0
    while IFS="$(printf '\t')" read -r key value rest; do
        case "$key" in
            name) name=$value has_name=1 ;;
            description) description=$value has_description=1 ;;
            license|metadata|allowed-tools) : ;;
            compatibility)
                if [ "${#value}" -gt 500 ]; then
                    echo "  compatibility is ${#value} characters (at most 500)."
                    frontmatter_failed=1
                fi
                ;;
            hooks)
                echo "  WARNING: hooks run commands without the agent choosing to; check each one."
                ;;
            BODY)
                if [ "$value" -gt 500 ]; then
                    echo "  WARNING: SKILL.md body is $value lines (keep it under 500; move detail to references/)."
                fi
                if [ "$rest" -gt 20000 ]; then
                    echo "  WARNING: SKILL.md body is about $((rest / 4)) tokens (keep it under about 5,000)."
                fi
                ;;
            *)
                echo "  WARNING: $key is not a specification field; only some agents read it."
                ;;
        esac
    done < "$work_dir/frontmatter"

    if [ "$has_name" -eq 0 ] || [ -z "$name" ]; then
        echo "  Missing required field: name"
        frontmatter_failed=1
    else
        if [ "$name" != "$skill_name" ]; then
            echo "  name ($name) does not match the directory name ($skill_name)."
            frontmatter_failed=1
        fi
        if [ "${#name}" -gt 64 ] ||
            ! printf '%s\n' "$name" | grep -Eqx '[a-z0-9]+(-[a-z0-9]+)*'; then
            echo "  name must be 1-64 lower-case letters, digits and single inner hyphens."
            frontmatter_failed=1
        fi
        case "$name" in
            *anthropic*|*claude*)
                echo "  name contains a reserved word (anthropic or claude)."
                frontmatter_failed=1
                ;;
        esac
    fi
    if [ "$has_description" -eq 0 ] || [ -z "$description" ]; then
        echo "  Missing required field: description"
        frontmatter_failed=1
    else
        if [ "${#description}" -gt 1024 ]; then
            echo "  description is ${#description} characters (at most 1,024)."
            frontmatter_failed=1
        fi
        case "$description" in
            *[\<\>]*)
                echo "  description contains < or >, which some agents reject."
                frontmatter_failed=1
                ;;
        esac
    fi
    if [ "$frontmatter_failed" -eq 0 ]; then
        echo "  Passed (name, description and field limits)."
    else
        failed=1
    fi
}

# Prints "line<TAB>target" for each link in a Markdown file outside code, and
# "line<TAB>UNCLOSED-FENCE" for a code fence that is never closed. Reference
# definitions whose target wraps onto the next line, as Prettier writes long
# ones, are followed there.
extract_links() {
    awk '
        {
            s = $0
            t = s
            sub(/^ +/, "", t)
            indent = length(s) - length(t)
            if (in_fence) {
                if (substr(t, 1, 1) == fence_char) {
                    n = 0
                    while (substr(t, n + 1, 1) == fence_char) n++
                    if (n >= fence_len && substr(t, n + 1) ~ /^[ \t]*$/) in_fence = 0
                }
                next
            }
            if (indent <= 3 && (substr(t, 1, 3) == "```" || substr(t, 1, 3) == "~~~")) {
                fence_char = substr(t, 1, 1)
                fence_len = 0
                while (substr(t, fence_len + 1, 1) == fence_char) fence_len++
                in_fence = 1
                fence_line = NR
                next
            }
            gsub(/`[^`]*`/, "", s)
            if (pending) {
                pending = 0
                sub(/^[ \t]+/, "", s)
                if (s != "") print NR "\t" s
                next
            }
            if (s ~ /^ *\[[^]]*\]:/) {
                sub(/^ *\[[^]]*\]:[ \t]*/, "", s)
                if (s == "") pending = 1
                else print NR "\t" s
                next
            }
            while (match(s, /\]\([^)]*\)/)) {
                print NR "\t" substr(s, RSTART + 2, RLENGTH - 3)
                s = substr(s, RSTART + RLENGTH)
            }
        }
        END { if (in_fence) print fence_line "\tUNCLOSED-FENCE" }
    ' "$1"
}

# Checks relative links in authored Markdown, which is the Markdown an agent
# follows. A link that leaves the skill directory works only while the skill
# it points into is installed beside this one.
check_links() {
    echo "--- Links and code fences ---"
    links_failed=0
    tr '\0' '\n' < "$markdown_file_list" > "$work_dir/markdown-lines"
    while IFS= read -r file; do
        file_dir=$(dirname "$file")
        extract_links "$file" > "$work_dir/links"
        while IFS="$(printf '\t')" read -r line target; do
            if [ "$target" = UNCLOSED-FENCE ]; then
                echo "  $file:$line: code fence is never closed."
                links_failed=1
                continue
            fi
            target=${target%% *}
            target=${target#<}
            target=${target%>}
            case "$target" in
                ''|'#'*|*://*|mailto:*) continue ;;
            esac
            target=${target%%#*}
            if [ ! -e "$file_dir/$target" ]; then
                echo "  $file:$line: broken link: $target"
                links_failed=1
                continue
            fi
            target_dir=$(dirname "$file_dir/$target")
            target_dir=$(cd "$target_dir" && pwd -P)
            case "$target_dir/" in
                "$skill_dir"/*) : ;;
                *) echo "  WARNING: $file:$line: link leaves the skill directory: $target" ;;
            esac
        done < "$work_dir/links"
    done < "$work_dir/markdown-lines"
    if [ "$links_failed" -eq 0 ]; then
        echo "  Passed (relative links resolve; code fences are closed)."
    else
        failed=1
    fi
}

# A bundled file that no other file names is never loaded or run. Matching on
# the file name alone can miss an orphan, but does not report a used file.
check_unreferenced_files() {
    echo "--- Unreferenced files ---"
    for dir in references scripts assets templates; do
        [ -d "$skill_dir/$dir" ] || continue
        find "$skill_dir/$dir" -type f ! -path '*/__pycache__/*' ! -path '*/.ruff_cache/*' \
            ! -name .DS_Store
    done > "$work_dir/bundled"
    unreferenced=
    while IFS= read -r file; do
        base=$(basename "$file")
        if ! grep -rlF --exclude-dir=__pycache__ --exclude-dir=.ruff_cache -e "$base" "$skill_dir" |
            grep -vxF "$file" | grep -q .; then
            unreferenced="$unreferenced  $file
"
        fi
    done < "$work_dir/bundled"
    if [ -n "$unreferenced" ]; then
        printf '  WARNING: files no other file in the skill names (link them or remove them):\n%s' \
            "$unreferenced"
    else
        echo "  Passed (every bundled file is named elsewhere in the skill)."
    fi
}

# Risks particular to skills: links out of the skill expose files the reviewer
# never saw, !`command` lines in Claude Code skills run when the skill loads,
# and test runners collect test files they find under the working directory.
check_agent_risks() {
    echo "--- Agent-specific risks ---"
    risks_found=0
    find "$skill_dir" -type l > "$work_dir/symlinks"
    while IFS= read -r link; do
        target=$(readlink "$link")
        case "$target" in
            /*) target_path=$target ;;
            *) target_path="$(dirname "$link")/$target" ;;
        esac
        target_dir=$(cd "$(dirname "$target_path")" 2>/dev/null && pwd -P) || target_dir=
        case "$target_dir/" in
            "$skill_dir"/*) : ;;
            *)
                echo "  Symbolic link points outside the skill: $link -> $target"
                failed=1 risks_found=1
                ;;
        esac
    done < "$work_dir/symlinks"

    # A ! inside a code span, as in `!`, is text rather than a command.
    # shellcheck disable=SC2016 # the backticks are literal
    preprocess_hits=$(grep -rnE --include='*.md' '(^|[^`])!`' "$skill_dir" || true)
    if [ -n "$preprocess_hits" ]; then
        # shellcheck disable=SC2016 # the backticks are literal
        printf '  WARNING: !`command` lines run when the skill loads; check each one:\n%s\n' \
            "$preprocess_hits"
        risks_found=1
    fi

    test_files=$(find "$skill_dir" -type f \( -name 'conftest.py' -o -name 'test_*.py' \
        -o -name '*_test.py' -o -name '*.test.[jt]s' -o -name '*.spec.[jt]s' \))
    if [ -n "$test_files" ]; then
        printf '  WARNING: test runners collect these automatically from a working directory that contains the skill:\n%s\n' \
            "$test_files"
        risks_found=1
    fi
    if [ "$risks_found" -eq 0 ]; then
        echo "  No symbolic links out, load-time commands or collectable test files."
    fi
}

echo "=== Linting skill: $skill_name ==="
check_frontmatter

# markdownlint-cli2 - the shared config is the base; markdownlint-cli2 finds a
# skill's own .markdownlint.json itself and applies it on top. `--` makes it
# take the paths literally rather than as globs.
collect_authored_markdown > "$markdown_file_list"
if [ -s "$markdown_file_list" ]; then
    echo "--- markdownlint ---"
    # Without an installed markdownlint-cli2, run a pinned one through npx. The version matches
    # the one the owner's hooks repository pins for its lint-markdown hook (v0.2.0); keep the two
    # in sync.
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

# CSpell - spell-check authored Markdown with the skill-specific dictionary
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
check_links
check_unreferenced_files
check_agent_risks

# Heuristic scan for hardcoded identifiers (informational only)
echo "--- Heuristic scan ---"
ticket_hits=$(grep -rEn '[A-Z]{2,10}-[0-9]{3,}' "$skill_dir" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null \
    | grep -vE 'XXXX|<KEY>' || true)
# Digits inside a full commit hash or sha256 digest, as in a pinned source URL,
# are not an identifier, so those are removed before matching.
id_hits=$(grep -rEn '[0-9]{7,}' "$skill_dir" \
    --include='*.md' --include='*.sh' --include='*.py' 2>/dev/null \
    | grep -vE '^[^:]+:[0-9]+:sourceURL:' \
    | awk '{
        rest = $0
        text = ""
        while (match(rest, /[0-9a-f]+/)) {
            text = text substr(rest, 1, RSTART - 1) \
                (RLENGTH >= 40 ? " " : substr(rest, RSTART, RLENGTH))
            rest = substr(rest, RSTART + RLENGTH)
        }
        if ((text rest) ~ /[0-9][0-9][0-9][0-9][0-9][0-9][0-9]/) print
    }' || true)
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
echo "  See references/review-checklist.md for the full checklist."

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
