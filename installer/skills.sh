# Sourced by install.sh and test/install.sh; nothing is installed when this
# file is loaded. Input: dry_run (0 or 1).

# True if anything is at $1, including a dangling symlink, which -e misses
present() {
    [ -e "$1" ] || [ -L "$1" ]
}

agent_cli_available() {
    command -v "$1" >/dev/null 2>&1 || command -v "$1.exe" >/dev/null 2>&1
}

# Creates one symlink, $2 -> $1, leaving a correct one alone. The caller has
# already moved anything else at $2 aside.
link_one() (
    source="$1"
    target="$2"

    # -ef compares files, not text: under MSYS2 one file has several
    # spellings (/tmp and AppData\Local\Temp)
    if [ -L "$target" ] && [ "$target" -ef "$source" ]; then
        echo "ok (already linked): $target"
        return 0
    fi
    if [ "${dry_run:-0}" = 1 ]; then
        echo "[dry run] would link: $target -> $source"
        return 0
    fi
    mkdir -p "$(dirname "$target")"
    # Fails on Windows without Developer Mode
    if ! ln -s "$source" "$target"; then
        echo "failed to link: $target -> $source" >&2
        return 1
    fi
    echo "linked: $target -> $source"
)

# Moves <skills folder>/<name> to <skills folder>.bak/<name> (or <name>.N).
# Not beside it, where agents would load it as a second copy.
backup_skill() (
    skills_bak="$(dirname "$1").bak"
    backup="$skills_bak/$(basename "$1")"
    n=0
    while present "$backup"; do
        n=$((n + 1))
        backup="$skills_bak/$(basename "$1").$n"
    done
    mkdir -p "$skills_bak"
    echo "backing up existing skill: $1 -> $backup"
    mv "$1" "$backup"
)

# Links a skill, first moving anything else there aside. A dangling link
# holds nothing, so it is replaced without a backup: one left by a skill
# installed from another checkout that has since gone, for example.
link_skill() (
    source="$1"
    target="$2"
    if [ -L "$target" ] && [ ! -e "$target" ]; then
        if [ "${dry_run:-0}" = 1 ]; then
            echo "[dry run] would replace dangling link: $target -> $source"
            return 0
        fi
        echo "replacing dangling link: $target"
        rm "$target" || return 1
    elif present "$target" && ! { [ -L "$target" ] && [ "$target" -ef "$source" ]; }; then
        if [ "${dry_run:-0}" = 1 ]; then
            echo "[dry run] would back up then link skill: $target -> $source"
            return 0
        fi
        backup_skill "$target" || return 1
    fi
    link_one "$source" "$target"
)

# Removes links in skills folder $2 left dangling by a skill since renamed or
# removed from $1/skills/. Only those: a link the user made, or one to
# anywhere else, is left alone. readlink prints the target as link_one wrote
# it, which under MSYS2 is the same /d/... spelling as $1 (verified on
# Windows).
prune_skill_links() (
    repo_root="$1"
    for link in "$2"/*; do
        [ -L "$link" ] && [ ! -e "$link" ] || continue
        case "$(readlink "$link")" in
            "$repo_root/skills/"*) ;;
            *) continue ;;
        esac
        if [ "${dry_run:-0}" = 1 ]; then
            echo "[dry run] would remove stale skill link: $link"
        else
            echo "removing stale skill link: $link"
            rm "$link"
        fi
    done
)

# Removes the link to skill $1 at $2 that earlier versions made in Antigravity
# CLI's own folder; agy also reads the shared folder, $3. Only a link to this
# clone's skill goes. If agy's folder is itself a link to the shared one, the
# link there is the shared link, and stays.
remove_redundant_link() (
    source="$1"
    link="$2"
    shared="$3"
    [ -L "$link" ] && [ "$link" -ef "$source" ] || return 0
    [ "$(dirname "$link")" -ef "$shared" ] && return 0
    if [ "${dry_run:-0}" = 1 ]; then
        echo "[dry run] would remove redundant skill link: $link"
    else
        echo "removing redundant skill link: $link"
        rm "$link"
    fi
)

# Every folder in skills/ is a skill, so the folder itself is the list.
# ~/.agents/skills/ is the shared folder, which Copilot CLI and Antigravity
# CLI read; Claude Code gets links in its own folder when its command is on
# PATH. A failed link returns at once: each call says so
# rather than relying on set -e, which sh ignores while a caller tests the
# result, as in `if install_skills ...`.
install_skills() (
    repo_root="$1"
    for source in "$repo_root"/skills/*/; do
        source="${source%/}"
        skill="${source##*/}"
        link_skill "$source" "$HOME/.agents/skills/$skill" || return 1
        if agent_cli_available claude; then
            link_skill "$source" "$HOME/.claude/skills/$skill" || return 1
        fi
        remove_redundant_link "$source" "$HOME/.gemini/antigravity-cli/skills/$skill" \
            "$HOME/.agents/skills" || return 1
    done
    for skills in .agents/skills .claude/skills .gemini/antigravity-cli/skills; do
        prune_skill_links "$repo_root" "$HOME/$skills"
    done
)
