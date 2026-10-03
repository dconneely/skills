# config.template.sh - Template configuration for reviewing-skills.
# shellcheck shell=sh
#
# Copy this file outside the skill directory and set SKILL_REVIEW_CONFIG to it.
# Keep values blank in this template so it is safe to publish.

# Regex used to detect organisation-specific markers outside config.sh files.
# Use a pipe-separated list of private markers. Keep the populated file local.
INTERNAL_MARKERS_REGEX=""

export INTERNAL_MARKERS_REGEX
