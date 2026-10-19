#!/bin/sh

set -e

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"
# shellcheck source=installer/files.sh
. "$repo_dir/installer/files.sh"
# shellcheck source=installer/agents.sh
. "$repo_dir/installer/agents.sh"

# Every folder in skills/, which install_authored_skills() links
authored_skills=$(cd "$repo_dir/skills" && for dir in */; do echo "${dir%/}"; done)

instruction_home="$tmp/instructionhome"
instruction_bin="$tmp/instruction-bin"
mkdir -p "$instruction_bin"
install_instructions() {
    (HOME="$instruction_home" PATH="$instruction_bin:/usr/bin:/bin" install_agent_instructions "$repo_dir")
}
dry_run=0
install_instructions >/dev/null
check "agent instructions: absent CLIs create no configuration" [ ! -e "$instruction_home" ]
mkdir -p "$instruction_home/.agents" "$instruction_home/.copilot" \
    "$instruction_home/.claude" "$instruction_home/.gemini"
ln -s "$repo_dir/agents/AGENTS.md" "$instruction_home/.agents/AGENTS.md"
install_instructions >/dev/null
for entry in .copilot/copilot-instructions.md .claude/CLAUDE.md .gemini/GEMINI.md; do
    check "agent instructions: existing directory alone does not install $entry" \
        [ ! -e "$instruction_home/$entry" ]
done
for suffix in "" .exe; do
    for cli in copilot claude agy; do
        printf '#!/bin/sh\nexit 0\n' > "$instruction_bin/$cli$suffix"
        chmod +x "$instruction_bin/$cli$suffix"
    done
    dry_run=1
    preview=$(HOME="$tmp/fresh-instruction-home" PATH="$instruction_bin:/usr/bin:/bin" \
        install_agent_instructions "$repo_dir")
    check "agent instructions ($suffix): fresh dry run previews Copilot link" \
        sh -c 'printf "%s\n" "$1" | grep -q "would link: .*copilot-instructions.md"' sh "$preview"
    check "agent instructions ($suffix): fresh dry run previews Antigravity link" \
        sh -c 'printf "%s\n" "$1" | grep -q "would link: .*GEMINI.md"' sh "$preview"
    check "agent instructions ($suffix): fresh dry run creates no home" \
        [ ! -e "$tmp/fresh-instruction-home" ]
    install_instructions >/dev/null
    for entry in .copilot/copilot-instructions.md .claude/CLAUDE.md .gemini/GEMINI.md; do
        check "agent instructions ($suffix): dry run leaves $entry absent" \
            [ ! -e "$instruction_home/$entry" ]
        echo private > "$instruction_home/$entry"
    done
    dry_run=0
    install_instructions >/dev/null
    for entry in .copilot/copilot-instructions.md .gemini/GEMINI.md; do
        check "agent instructions ($suffix): $entry is a symlink" \
            [ -L "$instruction_home/$entry" ]
        check "agent instructions ($suffix): $entry resolves to shared instructions" \
            [ "$instruction_home/$entry" -ef "$instruction_home/.agents/AGENTS.md" ]
    done
    check "agent instructions ($suffix): Claude import is a regular file" \
        is_real_file "$instruction_home/.claude/CLAUDE.md"
    check "agent instructions ($suffix): Claude import matches the template" \
        cmp -s "$instruction_home/.claude/CLAUDE.md" "$repo_dir/agents/CLAUDE.md"
    install_instructions >/dev/null
    for entry in .copilot/copilot-instructions.md .claude/CLAUDE.md .gemini/GEMINI.md; do
        check "agent instructions ($suffix): existing $entry preserved" \
            [ "$(cat "$instruction_home/$entry.bak")" = private ]
        check "agent instructions ($suffix): repeated install makes no extra backup" \
            [ ! -e "$instruction_home/$entry.bak.1" ]
        rm "$instruction_home/$entry" "$instruction_home/$entry.bak"
    done
    for cli in copilot claude agy; do
        rm "$instruction_bin/$cli$suffix"
    done
done

for entry in .copilot/copilot-instructions.md .claude/CLAUDE.md .gemini/GEMINI.md; do
    echo private > "$instruction_home/$entry"
done
install_instructions >/dev/null
for entry in .copilot/copilot-instructions.md .claude/CLAUDE.md .gemini/GEMINI.md; do
    check "agent instructions: absent CLI preserves existing $entry" \
        [ "$(cat "$instruction_home/$entry")" = private ]
done
if (
    agent_cli_available() { return 0; }
    link_one() { return 1; }
    template_one() { return 1; }
    install_agent_instructions "$repo_dir"
) > "$tmp/instruction-failure.log" 2>&1; then
    check "agent instructions: optional failures do not abort installation" true
else
    check "agent instructions: optional failures do not abort installation" false
fi
for cli in "Copilot CLI" "Claude Code" "Antigravity CLI"; do
    check "agent instructions: $cli installation failure warns" \
        grep -q "warning: could not install $cli instructions" "$tmp/instruction-failure.log"
done

skill_home="$tmp/skillhome"
cli_bin="$tmp/cli-bin"
mkdir -p "$cli_bin"
mkdir -p "$skill_home"
install_skills() {
    (HOME="$skill_home" PATH="$cli_bin:/usr/bin:/bin" install_authored_skills "$repo_dir")
}
dry_run=1
install_skills >/dev/null
check "authored skills: dry run creates no discovery directory" [ ! -e "$skill_home/.agents" ]
dry_run=0
install_skills >/dev/null
check "authored skills: absent Copilot left alone" [ ! -e "$skill_home/.copilot" ]
mkdir -p "$skill_home/.copilot"
install_skills >/dev/null
check "authored skills: Copilot uses shared skills without a duplicate directory" \
    [ ! -e "$skill_home/.copilot/skills" ]
check "authored skills: absent Claude CLI leaves its skills unlinked" \
    [ ! -e "$skill_home/.claude/skills" ]
check "authored skills: absent Antigravity CLI leaves its skills unlinked" \
    [ ! -e "$skill_home/.gemini/antigravity-cli/skills" ]
for skill in $authored_skills; do
    check "authored skills: $skill discoverable through shared link" \
        [ "$skill_home/.agents/skills/$skill/SKILL.md" -ef "$repo_dir/skills/$skill/SKILL.md" ]
done

mkdir -p "$skill_home/.claude" "$skill_home/.gemini"
cat > "$cli_bin/claude.exe" <<'STUB'
#!/bin/sh
exit 0
STUB
cat > "$cli_bin/agy" <<'STUB'
#!/bin/sh
exit 0
STUB
chmod +x "$cli_bin/claude.exe" "$cli_bin/agy"
install_skills >/dev/null
for skill in $authored_skills; do
    check "authored skills: Claude CLI links $skill" \
        [ "$skill_home/.claude/skills/$skill" -ef "$repo_dir/skills/$skill" ]
    check "authored skills: Antigravity CLI links $skill" \
        [ "$skill_home/.gemini/antigravity-cli/skills/$skill" -ef "$repo_dir/skills/$skill" ]
done

rm "$skill_home/.claude/skills/authoring-skills"
mkdir -p "$skill_home/.claude/skills/authoring-skills"
echo fixture > "$skill_home/.claude/skills/authoring-skills/SKILL.md"
echo private > "$skill_home/.claude/skills/authoring-skills/extra.txt"
dry_run=1
install_skills >/dev/null
check "authored skills: conflicting folder survives dry run" \
    [ "$(cat "$skill_home/.claude/skills/authoring-skills/extra.txt")" = private ]
dry_run=0
install_skills >/dev/null
check "authored skills: whole conflicting folder preserved outside discovery" \
    [ "$(cat "$skill_home/.claude/skills.bak/authoring-skills/extra.txt")" = private ]
for agent in .agents .claude .gemini/antigravity-cli; do
    for skill in $authored_skills; do
        check "authored skills: $agent/$skill linked" \
            [ "$skill_home/$agent/skills/$skill" -ef "$repo_dir/skills/$skill" ]
    done
done
install_skills >/dev/null
check "authored skills: repeated install makes no extra backup" \
    [ ! -e "$skill_home/.claude/skills.bak/authoring-skills.1" ]

# Roll back only the tested skill; the original folder includes all private data.
rm "$skill_home/.claude/skills/authoring-skills"
mv "$skill_home/.claude/skills.bak/authoring-skills" "$skill_home/.claude/skills/authoring-skills"
check "authored skills: rollback restores original content" \
    [ "$(cat "$skill_home/.claude/skills/authoring-skills/SKILL.md")" = fixture ]
check "authored skills: rollback retains extra data" \
    [ "$(cat "$skill_home/.claude/skills/authoring-skills/extra.txt")" = private ]

# Claude Code can share the common discovery directory rather than hold another copy.
skill_home="$tmp/sharedhome"
mkdir -p "$skill_home/.claude"
for skill in authoring-skills writing-documentation formatting-markdown writing-ste writing-git-commit-messages; do
    mkdir -p "$skill_home/.agents/skills/$skill"
    echo shared > "$skill_home/.agents/skills/$skill/SKILL.md"
done
ln -s "$skill_home/.agents/skills" "$skill_home/.claude/skills"
install_skills >/dev/null
for skill in authoring-skills writing-documentation formatting-markdown writing-ste writing-git-commit-messages; do
    check "authored skills: aliased discovery folder reaches tracked $skill" \
        [ "$skill_home/.claude/skills/$skill" -ef "$repo_dir/skills/$skill" ]
    check "authored skills: aliased original $skill backed up once" \
        [ "$(cat "$skill_home/.agents/skills.bak/$skill/SKILL.md")" = shared ]
done
check "authored skills: no duplicate backup through directory alias" \
    [ ! -e "$skill_home/.claude/skills.bak" ]
install_skills >/dev/null
for skill in writing-documentation formatting-markdown writing-ste writing-git-commit-messages; do
    check "authored skills: repeated $skill install preserves a single backup" \
        [ ! -e "$skill_home/.agents/skills.bak/$skill.1" ]
done

# A skill removed from skills/ leaves a dangling link, which the next
# install removes; a dangling link to anywhere else is the user's and stays.
# A scratch repository stands in for this one, whose skills must not change.
fake_repo="$tmp/fakerepo"
skill_home="$tmp/prunehome"
mkdir -p "$fake_repo/skills/old-skill" "$fake_repo/skills/kept-skill" \
    "$tmp/elsewhere" "$skill_home/.claude"
echo old > "$fake_repo/skills/old-skill/SKILL.md"
echo kept > "$fake_repo/skills/kept-skill/SKILL.md"
install_fake_skills() {
    (HOME="$skill_home" PATH="$cli_bin:/usr/bin:/bin" install_authored_skills "$fake_repo")
}
install_fake_skills >/dev/null
ln -s "$tmp/elsewhere" "$skill_home/.agents/skills/user-skill"
rm -r "$fake_repo/skills/old-skill" "$tmp/elsewhere"
dry_run=1
install_fake_skills >/dev/null
check "authored skills: dry run keeps a stale link" [ -L "$skill_home/.agents/skills/old-skill" ]
dry_run=0
install_fake_skills >/dev/null
for agent in .agents .claude .gemini/antigravity-cli; do
    check "authored skills: stale $agent link removed" [ ! -L "$skill_home/$agent/skills/old-skill" ]
    check "authored skills: current $agent link kept" \
        [ "$skill_home/$agent/skills/kept-skill" -ef "$fake_repo/skills/kept-skill" ]
done
check "authored skills: dangling link outside the repository kept" \
    [ -L "$skill_home/.agents/skills/user-skill" ]

unit_finish
