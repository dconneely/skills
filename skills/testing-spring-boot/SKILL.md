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

Use the narrowest test that proves the requirement, and tell the user what it does not prove. Take
the Boot version from the build, and keep the project's build tool, managed versions and existing
test clients.

## Boot 4 Slices

Boot 4 moved most slices to new packages, each in its own test starter. Add the starter as a test
dependency; of the slices below, `spring-boot-starter-test` alone has only `@JsonTest`. The names
below are for 4.0; for another release, check its [slice list][slices] and [migration
guide][migration].

| To test                       | Use               | Package under `org.springframework.boot` | Starter                               |
| ----------------------------- | ----------------- | ---------------------------------------- | ------------------------------------- |
| Controller, validation, rules | `@WebMvcTest`     | `webmvc.test.autoconfigure`              | `spring-boot-starter-webmvc-test`     |
| JSON as the app configures it | `@JsonTest`       | `test.autoconfigure.json`                | `spring-boot-starter-test`            |
| Outgoing `RestClient` request | `@RestClientTest` | `restclient.test.autoconfigure`          | `spring-boot-starter-restclient-test` |
| JPA repository                | `@DataJpaTest`    | `data.jpa.test.autoconfigure`            | `spring-boot-starter-data-jpa-test`   |
| JDBC SQL and mapping          | `@JdbcTest`       | `jdbc.test.autoconfigure`                | `spring-boot-starter-jdbc-test`       |

- Override a bean with `@MockitoBean`; Boot 4 removed `@MockBean`.
- Jackson 3 is the default: databind types are under `tools.jackson`, but annotations keep
  `com.fasterxml.jackson.annotation`.

## Security in Controller Tests

- Add `spring-boot-starter-security-test`. The `spring-security-test` library alone leaves
  `HttpSecurity` out of the slice, so its context does not start.
- `@WebMvcTest` does not load a `SecurityFilterChain` from a separate `@Configuration` class: add
  `@Import` for it. Otherwise the test runs against Boot's default rules, which also answer 401 to
  an anonymous request, so a wrong rule can pass.
- Test each rule with a user it allows, a user it refuses and no user. A test that calls the
  controller directly, or sets `addFilters = false`, checks no rule.
- `@WithMockUser` and `jwt()` prove permission rules. They do not prove signature, issuer, audience
  or expiry checks, or integration with the identity provider.

## What a Passing Test Can Hide

- A test that rolls back, as `@DataJpaTest` and `@JdbcTest` do by default, cannot show that a
  service commits. To prove a commit or a rollback, call the service without a test-managed
  transaction, then read the committed state separately.
- A data slice can replace the configured database with an embedded one. Where SQL, constraints or
  locking matter, use the real engine in Testcontainers with
  `@AutoConfigureTestDatabase(replace = NONE)`, and confirm which database the test used.
- Contexts and static containers are reused between tests, so state can leak from one to the next.
- Printing full requests and responses can put tokens and personal data in test reports.

[slices]: https://docs.spring.io/spring-boot/appendix/test-auto-configuration/slices.html
[migration]: https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide
