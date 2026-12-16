---
name: testing-spring-boot
description: >-
  Choose Spring Boot test slices and Spring Boot 4 / Spring Framework 7 test APIs, and state what
  each test proves. Load it before writing, fixing, reviewing or speeding up any test in a Spring
  Boot project, however small, such as a test for a controller, repository, service or HTTP client,
  a validation or status-code check, a JSON serialisation test, replacing @MockBean, or tests that
  each start the whole application context. Not for black-box E2E tests, or for tests of code that
  does not use Spring, such as a plain utility class.
license: MIT
metadata:
  adaptedFrom: https://github.com/github/awesome-copilot/blob/5269f7ea2d6c3a9bfda5ed878b6726cf509121fd/skills/spring-boot-testing/SKILL.md
  copyright: Copyright GitHub, Inc.
  modified: Rewritten as Spring-specific guidance on test slices, Boot 4 and Framework 7 test APIs and the limits of each test's evidence; removes mandatory Maven/JPA, coverage targets, reference examples and generic testing advice.
---

# Testing Spring Boot

Choose the narrowest Spring test that proves the requirement, with the APIs of the Boot and
Framework release the project actually uses, and say what the test does not prove.

## Establish the Stack

1. Read the build and the relevant tests, and record the resolved Boot, Framework, Java, JUnit,
   persistence and test-client versions. Use the project's build tool and managed versions; do not
   switch build tools or choose test libraries newer than the BOM manages. Done when the versions
   are recorded and the chosen test can run on the project's resolved classpath.

## Choose the Slice

Check the [test-slice documentation][slices] for the release in use: annotation packages and starter
names changed with Boot 4's modularisation.

| Required evidence                                       | Starting point                                                     | What it does not prove                                                      |
| ------------------------------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------------------------------- |
| Domain or service logic without framework behaviour     | Plain JUnit, existing fixtures and justified Mockito collaborators | Spring wiring, real SQL or authentication.                                  |
| MVC routing, validation and configured filter behaviour | `@WebMvcTest` with MockMvc or MockMvcTester                        | A real network, the full application or an external identity provider.      |
| Spring JDBC SQL and mapping                             | `@JdbcTest`, or a deliberately configured integration context      | A service commit, from a test that rolls back.                              |
| Spring Data JDBC repository behaviour                   | `@DataJdbcTest`, where that abstraction is already used            | A reason to introduce Spring Data JDBC into plain JDBC code.                |
| JPA repository behaviour                                | `@DataJpaTest`, only for an existing JPA stack                     | A reason to adopt JPA or Hibernate.                                         |
| Outbound REST client behaviour                          | `@RestClientTest` with the configured mock server                  | The remote system's real semantics or availability.                         |
| Configured JSON conversion                              | `@JsonTest` with the release's JSON helpers                        | The full HTTP or consumer contract.                                         |
| Application wiring with real dependencies               | `@SpringBootTest` with Testcontainers                              | Production readiness, or black-box behaviour it does not actually exercise. |

## Boot 4 and Framework 7

- Use the technology-specific test starters; the [Boot 4 migration guide][migration] lists the
  module and package moves.
- Use `@MockitoBean` to override a bean in the context; Boot 4 removed `@MockBean`.
- MockMvcTester gives AssertJ-style MVC assertions; it is not a real-network client.
- [RestTestClient][resttestclient] supports several bindings: say which one a test uses, and do not
  replace an existing test client merely because RestTestClient is newer.
- Boot 4 defaults to Jackson 3: databind types are under `tools.jackson`, while Jackson annotations
  keep `com.fasterxml.jackson.annotation`. Check configured helpers and imports rather than mixing
  Jackson 2 and 3 or renaming packages wholesale.

## Limits of the Evidence

- A test that rolls back, as `@DataJpaTest` and `@JdbcTest` do by default, cannot show that a
  service commits. For atomic state, history or audit requirements, run the service's own
  transaction without test-managed rollback, and check the committed state through a separate
  connection or an approved API.
- A data slice can replace the configured database with an embedded one. Where SQL, constraints or
  locking matter, keep the real engine (`@AutoConfigureTestDatabase` with `replace` set to `NONE`,
  and a Testcontainers instance of it), and confirm which database the test used.
- `@WithMockUser` or the `jwt()` request post-processor isolates permission rules; neither proves
  signature, issuer, audience or expiry checks, or integration with the identity provider.
- Keep the configured security filters in tests that need them; disabling them, as
  `@AutoConfigureMockMvc(addFilters = false)` does, to turn a failure green hides the failure.
- A `@MockitoBean` mock is not evidence about the real dependency.
- Cached contexts and static containers keep state between tests. Speed is not a reason to drop
  per-test isolation or to turn on container reuse globally.
- Keep full request and response printing, authentication headers, tokens and personal data out of
  test output and reports.

[slices]: https://docs.spring.io/spring-boot/appendix/test-auto-configuration/slices.html
[migration]: https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide
[resttestclient]: https://docs.spring.io/spring-framework/reference/testing/resttestclient.html
