---
name: testing-spring-boot
description: >-
  Select Spring Boot test boundaries and patterns. Use when writing or reviewing Java unit,
  Spring test-slice or database-backed integration tests, or adapting tests to Spring Boot 4
  and Spring Framework 7. Not for black-box E2E acceptance reviews or general service design.
license: MIT
metadata:
  adaptedFrom: https://github.com/github/awesome-copilot/blob/5269f7ea2d6c3a9bfda5ed878b6726cf509121fd/skills/spring-boot-testing/SKILL.md
  copyright: Copyright GitHub, Inc.
  modified: Standalone version-aware test guidance; removes mandatory Maven/JPA, arbitrary coverage targets and unreviewed reference examples.
---

# Testing Spring Boot

Choose the narrowest test boundary that proves the requirement, without confusing a mocked slice
with real dependency or running-service evidence. Preserve the project's selected build,
persistence, security and acceptance tools.

## Establish the Actual Stack

Read the build and relevant tests before selecting annotations or dependencies. Record the Boot,
Framework, Java, JUnit, persistence and test-client versions actually used.

Follow existing Gradle/Groovy or Maven conventions; do not switch build systems or choose
independently newest test libraries over managed versions. Separately configured Cucumber/Serenity
tests need explicit Platform/engine alignment, not a blind application of the service's BOM. Finish
when the chosen test can run on the project's resolved classpath.

## Select the Test Boundary

Consult the [Boot test-slice documentation][slices] for the selected release when choosing a slice
or its test module. Annotation/package and starter names changed with Boot 4's modularisation.

| Required evidence                                       | Appropriate starting boundary                                      | What it does not prove                                                             |
| ------------------------------------------------------- | ------------------------------------------------------------------ | ---------------------------------------------------------------------------------- |
| Domain/service logic without framework behaviour        | Plain JUnit, existing fixtures and justified Mockito collaborators | Spring wiring, real SQL or authentication trust.                                   |
| MVC routing, validation and configured filter behaviour | `@WebMvcTest` with MockMvc or MockMvcTester                        | A real network, full application or external identity provider.                    |
| Spring JDBC SQL/mapping                                 | `@JdbcTest` or a deliberately configured integration context       | Service-owned commit/history guarantees merely from rollback tests.                |
| Spring Data JDBC repository behaviour                   | `@DataJdbcTest` when that abstraction is selected                  | A mandate to introduce Spring Data JDBC into plain JDBC code.                      |
| JPA repository behaviour                                | `@DataJpaTest` only for an existing selected JPA stack             | A reason to adopt JPA/Hibernate for JDBC tests.                                    |
| Outbound REST client behaviour                          | `@RestClientTest` with the configured mock server                  | The real remote system's semantics or availability.                                |
| Configured JSON conversion                              | `@JsonTest` and release-appropriate JSON helpers                   | The complete HTTP or consumer compatibility contract.                              |
| Application wiring and real dependencies                | `@SpringBootTest` with the appropriate boundary and Testcontainers | Production readiness or black-box E2E unless the test actually uses that boundary. |

Keep lower-level and black-box tests distinct. Direct repository/SQL inspection can support an
integration test; an API-only E2E client must seed and observe through approved APIs.

## Boot 4 and Framework 7 Details

- Use the actual technology-specific test starters; do not copy Maven snippets as an instruction to
  change a Gradle build. Check the [Boot 4 migration guide][migration] for module/package moves.
- Use `@MockitoBean` for relevant context overrides. Boot 4 removed `@MockBean`; a context mock is
  not a substitute for a real dependency test.
- MockMvcTester offers AssertJ-style MVC assertions. It is not a real-network test client.
- [RestTestClient][resttestclient] can support several test bindings. Select and disclose the
  binding; do not replace an agreed REST Assured/Serenity client merely because it is newer.
- Boot 4 defaults to Jackson 3. Its databind types use `tools.jackson`; Jackson annotations retain
  their `com.fasterxml.jackson.annotation` namespace. Verify configured helpers and imports rather
  than mixing Jackson 2 and 3 or performing a blanket package rename.
- Cached contexts and static containers can retain state. Speed is not a reason to drop per-test
  isolation or globally enable container reuse.

Finish version adaptation when the selected APIs and modules resolve and the affected test runs, not
when an example claims Java/JUnit compatibility.

## Database and Transaction Evidence

Use the selected database engine for SQL, constraint, locking or transactional requirements. Ensure
a test slice does not silently replace PostgreSQL with an embedded database. Configure test database
replacement when needed and establish which database the test actually uses.

Rollback-scoped repository tests can be useful, but they cannot establish a service commit. For
atomic state/history/audit/receipt requirements, exercise service-owned transactions without a
blanket test-managed rollback and observe committed state through an independent connection or
approved API. Cover rejection/failure atomicity, concurrent visibility and restart durability when
the requirement needs them.

Use independent expected timelines and state; do not derive the assertion from the same result being
checked. Coordinate concurrent actions explicitly instead of relying on sleeps. Finish when the
required committed outcome and unchanged unrelated state are observed.

## Security, Fixtures And Diagnostics

Keep configured security filters in relevant tests. Do not bypass them just to turn a failure green.
A mock JWT may isolate permission rules, but it does not prove signature, issuer, audience, expiry,
ID-token rejection or real provider integration.

Use synthetic fixtures, scenario-local identities and the approved data-admission path for E2E. Do
not install a generator because an object has an arbitrary number of fields. Never retain full
request/response printing, authentication headers, token-endpoint bodies, credentials or personal
fields in diagnostics or test reports.

Do not change global Testcontainers properties, expose diagnostic endpoints or add persistent
instrumentation without the required approval.

## Verification and Completion

Map each required success, rejection, boundary and side-effect clause to explicit assertions.
Prioritise by requirement and risk; neither an arbitrary coverage percentage nor a fixed test-case
count establishes quality or justifies refactoring.

Use the existing runner's smallest relevant selectors and required format/analysis checks. Inspect
actual execution, failures and skipped checks. Report the boundary proved and its limits; new
annotations or passing mocks do not establish the full application outcome.

[slices]: https://docs.spring.io/spring-boot/appendix/test-auto-configuration/slices.html
[migration]: https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide
[resttestclient]: https://docs.spring.io/spring-framework/reference/testing/resttestclient.html
