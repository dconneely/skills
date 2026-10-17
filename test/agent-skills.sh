#!/bin/sh

set -e

# shellcheck source=test/common.sh
. "$(dirname "$0")/common.sh"
unit_init "$0"
# shellcheck source=installer/files.sh
. "$repo_dir/installer/files.sh"
# shellcheck source=installer/agents.sh
. "$repo_dir/installer/agents.sh"

skill_home="$tmp/skillhome"
mkdir -p "$skill_home"
install_skills() { (HOME="$skill_home" install_authored_skills "$repo_dir"); }
dry_run=1
install_skills >/dev/null
check "authored skills: dry run creates no discovery directory" [ ! -e "$skill_home/.agents" ]
dry_run=0
install_skills >/dev/null
check "authored skills: absent Copilot left alone" [ ! -e "$skill_home/.copilot" ]
check "authored skills: absent Claude left alone" [ ! -e "$skill_home/.claude" ]
for skill in creating-skills reviewing-skills writing-documentation formatting-markdown writing-ste; do
    check "authored skills: $skill discoverable through shared link" \
        [ "$skill_home/.agents/skills/$skill/SKILL.md" -ef "$repo_dir/skills/$skill/SKILL.md" ]
done

mkdir -p "$skill_home/.copilot/skills/creating-skills" "$skill_home/.claude/skills"
echo fixture > "$skill_home/.copilot/skills/creating-skills/SKILL.md"
echo private > "$skill_home/.copilot/skills/creating-skills/extra.txt"
dry_run=1
install_skills >/dev/null
check "authored skills: conflicting folder survives dry run" \
    [ "$(cat "$skill_home/.copilot/skills/creating-skills/extra.txt")" = private ]
dry_run=0
install_skills >/dev/null
check "authored skills: whole conflicting folder preserved outside discovery" \
    [ "$(cat "$skill_home/.copilot/skills.bak/creating-skills/extra.txt")" = private ]
for agent in .agents .copilot .claude; do
    for skill in creating-skills reviewing-skills writing-documentation formatting-markdown writing-ste; do
        check "authored skills: $agent/$skill linked" \
            [ "$skill_home/$agent/skills/$skill" -ef "$repo_dir/skills/$skill" ]
    done
done
install_skills >/dev/null
check "authored skills: repeated install makes no extra backup" \
    [ ! -e "$skill_home/.copilot/skills.bak/creating-skills.1" ]

# Roll back only the tested skill; the original folder includes all private data.
rm "$skill_home/.copilot/skills/creating-skills"
mv "$skill_home/.copilot/skills.bak/creating-skills" "$skill_home/.copilot/skills/creating-skills"
check "authored skills: rollback restores original content" \
    [ "$(cat "$skill_home/.copilot/skills/creating-skills/SKILL.md")" = fixture ]
check "authored skills: rollback retains extra data" \
    [ "$(cat "$skill_home/.copilot/skills/creating-skills/extra.txt")" = private ]

# Copilot can share the common discovery directory rather than hold another copy.
skill_home="$tmp/sharedhome"
mkdir -p "$skill_home/.copilot"
for skill in creating-skills writing-documentation formatting-markdown writing-ste; do
    mkdir -p "$skill_home/.agents/skills/$skill"
    echo shared > "$skill_home/.agents/skills/$skill/SKILL.md"
done
ln -s "$skill_home/.agents/skills" "$skill_home/.copilot/skills"
install_skills >/dev/null
for skill in creating-skills writing-documentation formatting-markdown writing-ste; do
    check "authored skills: aliased discovery folder reaches tracked $skill" \
        [ "$skill_home/.copilot/skills/$skill" -ef "$repo_dir/skills/$skill" ]
    check "authored skills: aliased original $skill backed up once" \
        [ "$(cat "$skill_home/.agents/skills.bak/$skill/SKILL.md")" = shared ]
done
check "authored skills: no duplicate backup through directory alias" \
    [ ! -e "$skill_home/.copilot/skills.bak" ]
install_skills >/dev/null
for skill in writing-documentation formatting-markdown writing-ste; do
    check "authored skills: repeated $skill install preserves a single backup" \
        [ ! -e "$skill_home/.agents/skills.bak/$skill.1" ]
done

unit_finish
