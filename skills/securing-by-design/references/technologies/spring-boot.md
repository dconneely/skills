---
ownership: authored
---

# Spring Boot

Read this when the system has Spring Boot or Spring Security components. It covers the framework's
defaults and the places where a design decision silently changes them. Also read [java.md](java.md);
for OAuth 2.0 resource servers and clients, read [oauth2-and-oidc.md](oauth2-and-oidc.md).

## Contents

- Request authorisation
- Object-level authorisation
- CSRF
- Actuator and management endpoints
- Data binding and exposure
- Configuration and secrets
- Evidence to collect

## Request Authorisation

With Spring Security on the classpath and no configuration, every request needs authentication. As
soon as the application declares its own `SecurityFilterChain`, the rules it declares are the only
rules (A01:2025, ASVS V8):

- Rules are evaluated in the order declared and the first match wins, so a broad `permitAll` early
  in the chain overrides every narrower rule after it.
- End every chain with `anyRequest().denyAll()`, or at least `anyRequest().authenticated()`. A chain
  that ends with `permitAll`, or has no catch-all, fails open for every new endpoint.
- Authorisation runs on every dispatch, including `FORWARD` and `ERROR`. Permitting those dispatcher
  types is reasonable; permitting the error path's URL for every request is not.
- With several `SecurityFilterChain` beans, check each one's `securityMatcher` and order: a request
  that no chain matches is not protected by any of them.

## Object-Level Authorisation

URL rules decide who may call an endpoint, not which records they may touch. Broken object-level
authorisation (API1:2023, CWE-639) is the most common way a correctly authenticated user reads or
changes another user's data.

- Check ownership or tenancy where the record is loaded: in a repository query that filters by the
  caller (`findByIdAndOwnerId`), or in a method-security rule (`@PreAuthorize`, `@PostAuthorize`
  with `@EnableMethodSecurity`) that compares the record with the principal.
- A check in the controller alone is a single control on one path; a second endpoint or a message
  listener that loads the same entity bypasses it. Prefer enforcement at the service or data layer,
  and count each as a separate control only if they can fail independently.

## CSRF

Spring Security protects state-changing requests against CSRF by default (CWE-352). Disabling it is
safe only when no request is authenticated by something the browser sends automatically, such as a
session cookie or HTTP Basic credentials. An API that uses bearer tokens in a header and no cookies
may disable it; an application that mixes cookie sessions and APIs may not, for the cookie paths.

## Actuator and Management Endpoints

By default only `health` is exposed over HTTP. Exposure is a configuration decision with a large
blast radius (CWE-200, A02:2025):

- `heapdump` returns a copy of the process memory, including secrets, tokens and personal data in
  use. `env`, `configprops` and `loggers` reveal or change configuration; values of `env` and
  `configprops` are masked by default unless `show-values` is changed.
- With Spring Security present and no custom chain, Spring Boot secures every actuator endpoint
  except `health`. A custom `SecurityFilterChain` replaces that protection, so the application must
  then secure the endpoints itself.
- Serve management endpoints on a separate port that is not exposed outside the cluster, and expose
  only the endpoints that operations need (`management.endpoints.web.exposure.include`), as two
  independent controls.

## Data Binding and Exposure

- Binding request bodies or parameters directly onto JPA entities lets a caller set fields the form
  never showed, such as `role` or `ownerId` (mass assignment, API3:2023, CWE-915). Bind to request
  objects that hold only the fields the operation accepts.
- Returning entities directly serialises every field, including ones added later. Return response
  objects with explicit fields (API3:2023).
- Spring Data REST exports repositories as REST endpoints automatically; if it is on the classpath,
  each repository is an entry point to model.

## Configuration and Secrets

- Credentials in `application.yml` or `application.properties` are in the artifact and the
  repository. Load them from the environment or a secrets manager, and keep the committed files to
  placeholders (A02:2025, ASVS V13).
- Profiles change security behaviour. Record which profile production runs, and check that
  development-only features, such as DevTools or an H2 console, cannot be enabled there.
- Error responses: do not enable stack traces or exception messages in production responses; log
  them instead (A10:2025, CWE-209).

## Evidence to Collect

- Every `SecurityFilterChain` bean: its matcher, its order, and its last rule.
- `@EnableMethodSecurity` and the `@PreAuthorize` and `@PostAuthorize` rules on services.
- Repository methods that load records by ID without a caller or tenant condition.
- `management.*` properties in every profile, and the network exposure of the management port.
- `csrf` configuration and how each endpoint is authenticated.
- Controllers that accept or return entity types.

## Sources

- Spring Security, [Authorize HTTP requests][authz], [Method security][method] and [CSRF][csrf]
- Spring Boot, [Actuator endpoints][actuator]
- OWASP, [API Security Top 10:2023][api]

[authz]:
  https://docs.spring.io/spring-security/reference/servlet/authorization/authorize-http-requests.html
[method]:
  https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html
[csrf]: https://docs.spring.io/spring-security/reference/features/exploits/csrf.html
[actuator]: https://docs.spring.io/spring-boot/reference/actuator/endpoints.html
[api]: https://api-security.owasp.org/editions/2023/en/0x11-t10
