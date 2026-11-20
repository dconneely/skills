---
name: updating-gradle-and-github-dependencies
description: >-
  Update Gradle dependencies, plugins, the wrapper, temporary overrides and pinned GitHub Actions
  versions across a repository. Use when asked to update, bump or refresh dependencies, plugins or
  actions; when asked to fix Dependabot or code-scanning dependency alerts by changing versions;
  when asked whether dependency updates are due. Not for writing or hardening workflow definitions
  (use securing-github-actions) or for application code changes.
---

# Updating Gradle and GitHub Dependencies

Produce one reviewable set of dependency changes. Apply the seven-day cooling-off period unless the
user approves an earlier fix for a critical or high vulnerability. Confirm major and minor bumps
with the user, and run the project's unit, integration and E2E tests or report their omission.

## When to Use This Skill

- The user asks to update, bump or refresh Gradle dependencies, plugins, the wrapper or GitHub
  Actions.
- The user asks to resolve Dependabot or code-scanning alerts by changing versions.
- The user asks whether anything is due for update, including a review of recent update commits.

## When Not to Use This Skill

- Writing, reviewing or hardening a workflow definition (use `securing-github-actions`). That skill
  also owns the pinning rules this skill applies to actions.
- Authoring commit messages (use `writing-git-commit-messages`).
- Changes to application code that an update makes necessary beyond a compile fix; report them
  instead.

## Steps

1. Read the repository's Gradle instructions and `README.md`, where present, and recent
   `chore: Update ...` commits (`git log --grep`) to learn where versions live. Inspect the actual
   build structure for plugin management, version catalogs, platforms and BOMs, dependency
   constraints, `buildSrc`, convention plugins, included builds, module build files and the wrapper.
   Include pre-commit revisions and pinned actions when they are in scope. Done when every version
   source present in the project is identified and its management path is understood.
2. Read open alerts of the type relevant to the request. For dependency alerts, use `gh api` for
   `dependabot/alerts`; inspect `code-scanning/alerts` only when the task concerns a code-scanning
   alert. Do not query secret-scanning alerts for dependency updates: they are unrelated and may
   expose sensitive security metadata. Done when each relevant alert is classified as shipped
   (production classpath, image) or build-only, and has a fixed version, or is reported as not
   fixable by a version change. Code-scanning image alerts can be stale; confirm against the
   resolved `productionRuntimeClasspath` before acting.
3. List available updates: run `./gradlew dependencyUpdates`. For GitHub Actions, load
   `securing-github-actions` for the pinning rules and preview with
   `actions-up --dir .github -r --include-branches --min-age 7 --dry-run`. If `actions-up` is
   missing, use `pinact run --check --update --min-age 7` if it is available. If neither tool is
   installed, ask the user before installing one. Then check what these miss, including hard-coded
   BOMs, tools such as Checkstyle `toolVersion`, pre-commit hook revisions and the wrapper. Done
   when every applicable location from step 1 has a current and a latest version and no workflow
   file has changed (`git diff --stat .github`).
4. Apply the version rules below. Look up each candidate's release date (`last-modified` header on
   the Maven Central POM, the plugin portal, or the upstream release). Done when every candidate is
   recorded as apply, wait (with its eligible date), or ask (major, minor, or a pre-release that
   fixes a critical or high alert).
5. Before changing files, present two tables in the conversation:
   - **Proposed updates**: dependency/plugin/action, current resolved version and source, proposed
     version, release date, and how it will be updated (file, BOM property, constraint, wrapper task
     or action pin). Identify major/minor changes and expected effects such as reformatting.
   - **Not being updated**: every item with a later available version that is not proposed,
     including newer versions of items in the first table. Show the current version and source,
     later version, and reason for leaving it unchanged; include the eligible date for cooling-off.
     Every row in both tables must include the current resolved version and its management source.
     For overrides, trace the management chain: for example, an organisation-specific convention
     plugin may apply Spring Boot and its BOM, which manages a dependency before an explicit
     override or constraint. If already overridden, show both the managed baseline and the effective
     overridden version, with the override's file or BOM property. Verify this against the relevant
     project/configuration's `dependencyInsight` and build/BOM declarations; do not infer ownership
     from a version number. Ask the user to confirm the proposed set and resolve any major/minor or
     other approval decisions. Invoking this skill does not authorise edits before confirmation. If
     the proposed set changes, present the revised tables and obtain confirmation before applying
     the additional changes. Done when both tables account for every available update and the user
     has confirmed the exact set.
6. Edit the files. Use `./gradlew wrapper` for wrapper updates and, for Boot-managed artefacts, the
   project's existing override location, keeping its comment style for each override's reason and
   removal condition. For actions, choose between re-running the tool without `--dry-run` (with
   `--mode` and `--yes` to match the approved set) and editing the pins by hand, whichever applies
   exactly the approved set. Remove overrides that a managing BOM now supplies. Done when every
   change corresponds to the confirmed set, and `dependencies` or `dependencyInsight` shows each
   changed Gradle dependency resolved at its intended version.
7. Verify, in order: generation tasks (for example `openApiGenerate`), `test`, `integrationTest`,
   `check` (including Checkstyle and coverage), then E2E once, after the last edit. Check that
   Docker is running (`docker info`) before integration or local E2E tests; if it is not, ask the
   user to start it. Run E2E only as the repository documents it: locally, with dummy credentials
   and local fixtures, never against a shared environment. Done when each command is reported with
   its result, each skipped command is reported with the reason, and any app started for E2E has
   been stopped (its health endpoint no longer responds).
8. Report the changes, test results, items waiting for cooling-off with their eligible dates, and
   alerts that remain open with the reason. Offer to commit the changes, using
   `writing-git-commit-messages` for the message. Done when the user has answered the offer. Commit
   only after the user agrees, unless the user has said in this session that you may commit freely;
   leave pushing to the user.

## Version rules

- **Cooling-off**: adopt versions released at least 7 days before today, preferring the newest
  eligible version. Apply this to dependencies, plugins, actions and overrides. If a critical or
  high vulnerability has no fixed version that meets this age, present the youngest fixed version,
  its release date and the trade-off; ask whether to adopt it now or wait. Do not adopt it early
  without the user's explicit approval.
- **Vulnerability overrides**: keep the major and minor version and change only the patch version.
  If the fix needs a minor or major bump, or the project does not follow semantic versioning, ask
  first. Logback, for example, shipped a breaking change in a patch release, so ask.
- **Pre-releases**: skip alpha, beta, milestone and release-candidate versions. When a pre-release
  is the only fix for a critical or high alert, ask about it as for a major or minor bump.
- **Boot-managed artefacts**: override through the Spring Boot BOM property (for example
  `jackson-bom.version`, `logback.version`, `oracle-database.version`), set after the plugin that
  applies the BOM, not with a direct dependency version. Check the property name in the BOM POM.
- **Related families**: keep related artefacts aligned (Jackson 2 and 3 use separate BOMs).
- **Dependency locks and verification**: preserve them; never disable them to make a build pass.

## Gotchas

- `dependencyUpdates` reports only declared dependencies. Versions in `settings.gradle` plugin
  blocks, root `build.gradle` tool settings and BOM platforms need separate checks.
- Dependabot alerts attributed to `settings.gradle` often come from the build classpath of a plugin
  (for example the OpenAPI generator). They do not ship; upgrading the plugin may not change them.
- Passing local E2E tests with many skips is expected where the fixture skips them. Report the
  counts instead of treating skips as failures.

## References

- The repository's Gradle instructions and `README.md`, where present - read first in step 1 for its
  override procedure and test commands.
