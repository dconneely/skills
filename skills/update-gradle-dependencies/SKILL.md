---
name: update-gradle-dependencies
description: >-
  Update a Gradle build's dependencies, plugins, wrapper and overrides, under a seven-day
  cooling-off period with major and minor bumps confirmed separately. Invoke explicitly to update
  them, fix Dependabot or code-scanning alerts by changing versions, or check whether updates are
  due. Not for other build systems, or for pinned GitHub Actions (use securing-github-actions).
disable-model-invocation: true
---

# Update Gradle Dependencies

Produce one reviewable set of dependency changes under the [version rules](#version-rules),
including the seven-day cooling-off period and its explicit user waiver. Confirm major and minor
bumps separately with the user, and run the project's unit, integration and E2E tests or report
their omission.

## When to Use This Skill

Start this procedure only when the user explicitly invokes this skill.

- The user asks to update, bump or refresh Gradle dependencies, plugins or the wrapper.
- The user asks to resolve Dependabot or code-scanning alerts by changing versions.
- The user asks whether anything is due for update, including a review of recent update commits.

## When Not to Use This Skill

- Pinned GitHub Actions, and writing, reviewing or hardening a workflow (use
  `securing-github-actions`). When a request covers both, update the Gradle build here and load that
  skill for the actions.
- Authoring commit messages (use `writing-commit-messages`).
- Changes to application code that an update makes necessary beyond a compile fix; report them
  instead.

## Steps

1. Read the repository's Gradle instructions and `README.md`, where present, and recent
   `chore: update ...` commits (`git log -i --grep`) to learn where versions live. Inspect the
   actual build structure for plugin management, version catalogs, platforms and BOMs, dependency
   constraints, `buildSrc`, convention plugins, included builds, module build files and the wrapper.
   Include pre-commit revisions when they are in scope. Done when every version source present in
   the project is identified and its management path is understood.
2. Read open alerts of the type relevant to the request. For dependency alerts, use `gh api` for
   `dependabot/alerts`; inspect `code-scanning/alerts` only when the task concerns a code-scanning
   alert. Do not query secret-scanning alerts for dependency updates: they are unrelated and may
   expose sensitive security metadata. Done when each relevant alert is classified as shipped
   (production classpath, image) or build-only, and has a fixed version, or is reported as not
   fixable by a version change. Code-scanning image alerts can be stale; confirm against the
   resolved `productionRuntimeClasspath` before acting.
3. List available updates: run `./gradlew dependencyUpdates`. Then check what it misses, including
   hard-coded BOMs, tools such as Checkstyle `toolVersion`, pre-commit hook revisions and the
   wrapper. Done when every applicable location from step 1 has a current and a latest version.
4. Apply the version rules below. Look up each candidate's release date (`last-modified` header on
   the Maven Central POM, the plugin portal, or the upstream release). Done when every candidate is
   recorded as apply, wait (with its eligible date), or ask for approval of a major or minor change
   or a pre-release that fixes a critical or high alert.
5. Before changing files, present two tables in the conversation. Every row in both shows the
   current resolved version and its management source.
   - **Proposed updates**: dependency or plugin; proposed version; release date; how it will be
     updated (file, BOM property, constraint or wrapper task); and expected effects such as
     reformatting. Mark major and minor changes. For a version included under a cooling-off waiver,
     add its eligible date and known trade-offs.
   - **Not being updated**: every item with a later available version that is not proposed,
     including newer versions of items in the first table, with the later version and the reason,
     and the eligible date where the reason is cooling-off.

   For an override, trace the management chain: for example, an organisation-specific convention
   plugin may apply Spring Boot and its BOM, which manages a dependency before an explicit override
   or constraint. Show both the managed baseline and the effective overridden version, with the
   override's file or BOM property, verified against the relevant project and configuration's
   `dependencyInsight` and build or BOM declarations rather than inferred from a version number.

   Ask the user to confirm the exact set, and each major or minor change separately. A version the
   user asked for by name is approved for the exact set, but does not approve other updates or waive
   separate major or minor approval. An explicit cooling-off waiver identifies the affected update
   but does not approve other updates. If the set changes, present revised tables and confirm the
   additions before applying them. Done when both tables account for every available update and the
   user has confirmed the exact set.

6. Edit the files. Use `./gradlew wrapper` for wrapper updates and, for Boot-managed artefacts, the
   project's existing override location, keeping its comment style for each override's reason and
   removal condition. Remove overrides that a managing BOM now supplies. Done when every change
   corresponds to the confirmed set, and `dependencies` or `dependencyInsight` shows each changed
   Gradle dependency resolved at its intended version.
7. Verify, in order: generation tasks (for example `openApiGenerate`), `test`, `integrationTest`,
   `check` (including Checkstyle and coverage), then E2E once, after the last edit. Check that
   Docker is running (`docker info`) before integration or local E2E tests; if it is not, ask the
   user to start it. Run E2E only as the repository documents it: locally, with dummy credentials
   and local fixtures, never against a shared environment. Done when each command is reported with
   its result, each skipped command is reported with the reason, and any app started for E2E has
   been stopped (its health endpoint no longer responds).
8. Report the changes, test results, items waiting for cooling-off with their eligible dates, and
   alerts that remain open with the reason. Offer to commit the changes, using
   `writing-commit-messages` for the message. Done when the user has answered the offer. Commit only
   after the user agrees, unless the user has said in this session that you may commit freely; leave
   pushing to the user.

## Version Rules

- **Cooling-off**: propose the newest version released at least 7 days before today, for
  dependencies, plugins and overrides. List a newer version under "Not being updated" with the date
  it becomes eligible, without offering it.
  - **User waiver**: the user may explicitly waive the cooling-off period for a specified update,
    including one already identified in the conversation without repeating its version. Asking for a
    version by name also waives the period for that version. Identify the exact version, release
    date, eligible date, known trade-offs and any newly released versions it brings in. The waiver
    applies only to the specified update and its necessary managed changes; it does not waive
    separate major or minor approvals or the pre-release rule. Respect any higher-priority
    instruction that prohibits the waiver.
  - **A critical or high vulnerability with no fixed version old enough**: report the youngest fixed
    version with its release date, eligible date and trade-offs, and wait for an explicit waiver.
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
