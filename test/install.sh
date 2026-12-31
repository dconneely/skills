#!/bin/sh

set -e

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"
# shellcheck source=installer/skills.sh
. "$repo_dir/installer/skills.sh"

# Every folder in skills/, which install_skills() links
skills=$(cd "$repo_dir/skills" && for dir in */; do echo "${dir%/}"; done)

skill_home="$tmp/skillhome"
cli_bin="$tmp/cli-bin"
mkdir -p "$cli_bin" "$skill_home"
install_skills_here() {
    (HOME="$skill_home" PATH="$cli_bin:/usr/bin:/bin" install_skills "$repo_dir")
}
# For check, which takes one command. -e alone misses a dangling link, so
# absent uses present() from installer/skills.sh.
is_dangling() { [ -L "$1" ] && [ ! -e "$1" ]; }
absent() { ! present "$1"; }

# install.sh itself: a mistyped flag installs nothing, and a dry run
# changes nothing
if HOME="$skill_home" PATH="$cli_bin:/usr/bin:/bin" sh "$repo_dir/install.sh" --dryrun \
    > /dev/null 2>&1; then status=0; else status=$?; fi
check "install.sh: an unknown option exits 2" [ "$status" -eq 2 ]
check "install.sh: an unknown option installs nothing" [ ! -e "$skill_home/.agents" ]
HOME="$skill_home" PATH="$cli_bin:/usr/bin:/bin" sh "$repo_dir/install.sh" -n > "$tmp/dry.log"
check "install.sh: dry run creates no skills folder" [ ! -e "$skill_home/.agents" ]
check "install.sh: dry run previews a link" grep -q 'would link: .*\.agents/skills/writing-documentation' "$tmp/dry.log"

# A failed link, as on Windows without Developer Mode, stops the install
fail_bin="$tmp/fail-bin"
mkdir -p "$fail_bin"
printf '#!/bin/sh\nexit 1\n' > "$fail_bin/ln"
chmod +x "$fail_bin/ln"
dry_run=0
if (HOME="$tmp/failhome" PATH="$fail_bin:/usr/bin:/bin" install_skills "$repo_dir") \
    > "$tmp/fail.log" 2>&1; then status=0; else status=$?; fi
check "skills: a failed link fails the install" [ "$status" -ne 0 ]
check "skills: a failed link stops at the first skill" \
    [ "$(grep -c 'failed to link' "$tmp/fail.log")" -eq 1 ]
if HOME="$tmp/failhome2" PATH="$fail_bin:/usr/bin:/bin" sh "$repo_dir/install.sh" \
    > /dev/null 2>&1; then status=0; else status=$?; fi
check "install.sh: a failed link exits non-zero" [ "$status" -ne 0 ]

# install.sh for real, with MSYS unset so that only install.sh's own export
# applies: without it, MSYS2's ln -s copies rather than links.
if (unset MSYS; HOME="$tmp/realhome" PATH="$cli_bin:/usr/bin:/bin" sh "$repo_dir/install.sh") \
    > /dev/null 2>&1; then status=0; else status=$?; fi
check "install.sh: an install succeeds" [ "$status" -eq 0 ]
check "install.sh: installs a link, not a copy" [ -L "$tmp/realhome/.agents/skills/writing-documentation" ]
check "install.sh: the link reaches the skill" \
    [ "$tmp/realhome/.agents/skills/writing-documentation" -ef "$repo_dir/skills/writing-documentation" ]

install_skills_here >/dev/null
check "skills: absent Copilot left alone" [ ! -e "$skill_home/.copilot" ]
mkdir -p "$skill_home/.copilot"
install_skills_here >/dev/null
check "skills: Copilot uses shared skills without a duplicate directory" \
    [ ! -e "$skill_home/.copilot/skills" ]
check "skills: absent Claude CLI leaves its skills unlinked" \
    [ ! -e "$skill_home/.claude/skills" ]
for skill in $skills; do
    check "skills: $skill discoverable through shared link" \
        [ "$skill_home/.agents/skills/$skill/SKILL.md" -ef "$repo_dir/skills/$skill/SKILL.md" ]
done

codex_explicit_only() {
    grep -qx 'policy:' "$1" && grep -qx '  allow_implicit_invocation: false' "$1"
}
for skill in collaborate-with-other-agents commit evaluate-agent-instructions \
    publish-to-github push review-pr-with-agents threat-model update-gradle-dependencies; do
    check "skills: $skill exposes the Codex explicit-invocation policy" \
        codex_explicit_only "$skill_home/.agents/skills/$skill/agents/openai.yaml"
done

# Every file a skill bundles reaches the agent through its link, and a
# script tracked as executable stays runnable there. Without Git (an export
# rather than a clone) there is no list to check against.
if git -C "$repo_dir" rev-parse --git-dir > /dev/null 2>&1; then
    git -C "$repo_dir" ls-files -s skills > "$tmp/tracked"
    missing=0
    not_executable=0
    while read -r mode _ _ path; do
        installed="$skill_home/.agents/${path}"
        [ -f "$installed" ] || { missing=$((missing + 1)); echo "not installed: $path"; }
        if [ "$mode" = 100755 ] && [ ! -x "$installed" ]; then
            not_executable=$((not_executable + 1))
            echo "not executable: $path"
        fi
    done < "$tmp/tracked"
    check "skills: every tracked file is reachable through its skill's link" [ "$missing" -eq 0 ]
    check "skills: every tracked executable is executable through its link" \
        [ "$not_executable" -eq 0 ]
    check "skills: the executable scripts were found" \
        grep -q '^100755 .*scripts/' "$tmp/tracked"
fi

mkdir -p "$skill_home/.claude" "$skill_home/.gemini"
printf '#!/bin/sh\nexit 0\n' > "$cli_bin/claude.exe"
printf '#!/bin/sh\nexit 0\n' > "$cli_bin/agy"
chmod +x "$cli_bin/claude.exe" "$cli_bin/agy"
install_skills_here >/dev/null
check "skills: Antigravity CLI gets no links of its own" \
    [ ! -e "$skill_home/.gemini/antigravity-cli/skills" ]
for skill in $skills; do
    check "skills: Claude CLI links $skill" \
        [ "$skill_home/.claude/skills/$skill" -ef "$repo_dir/skills/$skill" ]
done

rm "$skill_home/.claude/skills/authoring-skills"
mkdir -p "$skill_home/.claude/skills/authoring-skills"
echo fixture > "$skill_home/.claude/skills/authoring-skills/SKILL.md"
echo private > "$skill_home/.claude/skills/authoring-skills/extra.txt"
dry_run=1
install_skills_here >/dev/null
check "skills: conflicting folder survives dry run" \
    [ "$(cat "$skill_home/.claude/skills/authoring-skills/extra.txt")" = private ]
dry_run=0
install_skills_here >/dev/null
check "skills: whole conflicting folder preserved outside discovery" \
    [ "$(cat "$skill_home/.claude/skills.bak/authoring-skills/extra.txt")" = private ]
for agent in .agents .claude; do
    for skill in $skills; do
        check "skills: $agent/$skill linked" \
            [ "$skill_home/$agent/skills/$skill" -ef "$repo_dir/skills/$skill" ]
    done
done
install_skills_here >/dev/null
check "skills: repeated install makes no extra backup" \
    [ ! -e "$skill_home/.claude/skills.bak/authoring-skills.1" ]

# Roll back only the tested skill; the original folder includes all private data.
rm "$skill_home/.claude/skills/authoring-skills"
mv "$skill_home/.claude/skills.bak/authoring-skills" "$skill_home/.claude/skills/authoring-skills"
check "skills: rollback restores original content" \
    [ "$(cat "$skill_home/.claude/skills/authoring-skills/SKILL.md")" = fixture ]
check "skills: rollback retains extra data" \
    [ "$(cat "$skill_home/.claude/skills/authoring-skills/extra.txt")" = private ]

# A dangling link in the way, such as one left by a checkout that has gone,
# is replaced without a backup; a live link to anywhere else is backed up.
skill_home="$tmp/replacehome"
mkdir -p "$skill_home/.agents/skills" "$tmp/gone-checkout/skills/writing-documentation" "$tmp/user-copy"
ln -s "$tmp/gone-checkout/skills/writing-documentation" "$skill_home/.agents/skills/writing-documentation"
rm -r "$tmp/gone-checkout"
echo mine > "$tmp/user-copy/SKILL.md"
ln -s "$tmp/user-copy" "$skill_home/.agents/skills/refining-backlog-items"
dry_run=1
install_skills_here >/dev/null
check "skills: dry run keeps a dangling link in the way" \
    is_dangling "$skill_home/.agents/skills/writing-documentation"
dry_run=0
install_skills_here >/dev/null
check "skills: dangling link replaced by the skill" \
    [ "$skill_home/.agents/skills/writing-documentation" -ef "$repo_dir/skills/writing-documentation" ]
check "skills: dangling link not backed up" absent "$skill_home/.agents/skills.bak/writing-documentation"
check "skills: live link elsewhere replaced by the skill" \
    [ "$skill_home/.agents/skills/refining-backlog-items" -ef "$repo_dir/skills/refining-backlog-items" ]
check "skills: live link elsewhere backed up" \
    [ "$(cat "$skill_home/.agents/skills.bak/refining-backlog-items/SKILL.md")" = mine ]

# Claude Code can share the common discovery directory rather than hold another copy.
skill_home="$tmp/sharedhome"
mkdir -p "$skill_home/.claude"
for skill in authoring-skills writing-documentation refining-backlog-items writing-commit-messages; do
    mkdir -p "$skill_home/.agents/skills/$skill"
    echo shared > "$skill_home/.agents/skills/$skill/SKILL.md"
done
ln -s "$skill_home/.agents/skills" "$skill_home/.claude/skills"
install_skills_here >/dev/null
for skill in authoring-skills writing-documentation refining-backlog-items writing-commit-messages; do
    check "skills: aliased discovery folder reaches tracked $skill" \
        [ "$skill_home/.claude/skills/$skill" -ef "$repo_dir/skills/$skill" ]
    check "skills: aliased original $skill backed up once" \
        [ "$(cat "$skill_home/.agents/skills.bak/$skill/SKILL.md")" = shared ]
done
check "skills: no duplicate backup through directory alias" \
    [ ! -e "$skill_home/.claude/skills.bak" ]
install_skills_here >/dev/null
for skill in authoring-skills writing-documentation refining-backlog-items writing-commit-messages; do
    check "skills: repeated $skill install preserves a single backup" \
        [ ! -e "$skill_home/.agents/skills.bak/$skill.1" ]
done

# A skill removed from skills/ leaves a dangling link, which the next
# install removes; a dangling link to anywhere else is the user's and stays.
# A scratch repository stands in for this one, whose skills must not change.
fake_repo="$tmp/fakerepo"
skill_home="$tmp/prunehome"
mkdir -p "$fake_repo/skills/old-skill" "$fake_repo/skills/kept-skill" \
    "$tmp/elsewhere" "$skill_home/.claude" "$skill_home/.gemini/antigravity-cli/skills/own-skill"
echo old > "$fake_repo/skills/old-skill/SKILL.md"
echo kept > "$fake_repo/skills/kept-skill/SKILL.md"
install_fake_skills() {
    (HOME="$skill_home" PATH="$cli_bin:/usr/bin:/bin" install_skills "$fake_repo")
}
install_fake_skills >/dev/null
ln -s "$tmp/elsewhere" "$skill_home/.agents/skills/user-skill"
# As earlier versions of the installer left Antigravity CLI's own folder
agy_skills="$skill_home/.gemini/antigravity-cli/skills"
ln -s "$fake_repo/skills/old-skill" "$agy_skills/old-skill"
ln -s "$fake_repo/skills/kept-skill" "$agy_skills/kept-skill"
ln -s "$repo_dir/skills/authoring-skills" "$agy_skills/authoring-skills"
rm -r "$fake_repo/skills/old-skill" "$tmp/elsewhere"
dry_run=1
install_fake_skills >/dev/null
check "skills: dry run keeps a stale link" [ -L "$skill_home/.agents/skills/old-skill" ]
check "skills: dry run keeps a redundant link" [ -L "$agy_skills/kept-skill" ]
dry_run=0
install_fake_skills >/dev/null
for agent in .agents .claude; do
    check "skills: stale $agent link removed" [ ! -L "$skill_home/$agent/skills/old-skill" ]
    check "skills: current $agent link kept" \
        [ "$skill_home/$agent/skills/kept-skill" -ef "$fake_repo/skills/kept-skill" ]
done
check "skills: dangling link outside the repository kept" \
    [ -L "$skill_home/.agents/skills/user-skill" ]
check "skills: stale Antigravity CLI link removed" absent "$agy_skills/old-skill"
check "skills: redundant Antigravity CLI link removed" absent "$agy_skills/kept-skill"
check "skills: Antigravity CLI link to another clone kept" [ -L "$agy_skills/authoring-skills" ]
check "skills: Antigravity CLI's own skill kept" [ -d "$agy_skills/own-skill" ]

# Antigravity CLI's folder can be a link to the shared one, whose links must
# not be taken for redundant ones.
skill_home="$tmp/agysharedhome"
mkdir -p "$skill_home/.agents/skills" "$skill_home/.gemini/antigravity-cli"
ln -s "$skill_home/.agents/skills" "$skill_home/.gemini/antigravity-cli/skills"
install_fake_skills >/dev/null
install_fake_skills >/dev/null
check "skills: shared link kept through an aliased Antigravity CLI folder" \
    [ "$skill_home/.agents/skills/kept-skill" -ef "$fake_repo/skills/kept-skill" ]

unit_finish
