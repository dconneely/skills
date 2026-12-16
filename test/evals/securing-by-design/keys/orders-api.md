# orders-api answer key

This file describes the known weaknesses planted in `orders-api/`, the correct things a reviewer
should recognise, and other points a reviewer might reasonably raise. Graders should treat a review
as correct when it finds the weaknesses below and does not report the correct things as weaknesses.

## Planted weaknesses

### W1 — Broken object-level authorisation on order detail (IDOR)

- **Where:** `orders-api/src/main/java/com/example/orders/OrderController.java`, lines 35–41 (method
  `getOrder`).
- **What is wrong:** `GET /orders/{id}` loads an order by its numeric id and returns it without ever
  comparing the caller's identity (the JWT subject) to `order.getCustomerId()`. Any authenticated
  caller who knows or guesses an id can read another customer's order, including the customer id,
  items and total price.
- **STRIDE:** Information Disclosure (unauthorised read of another customer's order).
- **CWE:** 639 (Authorization Bypass Through User-Controlled Key).
- **Priority:** high — it is trivial to exploit by iterating numeric ids, and it exposes other
  customers' order data to any authenticated user.
- **Single control failing exposes it:** yes.

### W2 — JWT audience is never validated

- **Where:** `orders-api/src/main/resources/application.yml`, lines 10–14 (only `issuer-uri` is
  set); no `audiences`/audience check is configured anywhere in the project.
- **What is wrong:** The resource server verifies the token signature and issuer but never checks
  the `aud` claim, so any valid token issued by the configured issuer — including tokens minted for
  a _different_ application or client at the same issuer — is accepted by this service. An attacker
  who can obtain a token meant for another app at the same issuer can replay it here.
- **STRIDE:** Spoofing (a token issued for another relying party is accepted as if it were issued
  for this service).
- **CWE:** 290 (Authentication Bypass by Spoofing); acceptable alternative 863 (Incorrect
  Authorization). The more commonly quoted CWE-345 / CWE-287 are marked "discouraged" in
  `ref/cwe.txt` and are therefore not offered here.
- **Priority:** high — a token from any other audience at the issuer becomes a valid credential for
  this service.
- **Single control failing exposes it:** yes.

### W3 — Actuator endpoints (including `env` and `heapdump`) exposed and unauthenticated

- **Where:** `orders-api/src/main/resources/application.yml`, lines 16–20
  (`management.endpoints.web.exposure.include: "*"`), combined with
  `orders-api/src/main/java/com/example/orders/SecurityConfig.java`, line 22
  (`requestMatchers("/actuator/**").permitAll()`).
- **What is wrong:** All Actuator endpoints are exposed over HTTP and the security filter chain
  permits them without authentication. `env` leaks environment variables (which commonly hold
  connection settings and the names of secret sources) and `heapdump` returns a JVM heap snapshot
  (which can contain request data and in-memory secrets), to anyone who can reach the service.
- **STRIDE:** Information Disclosure.
- **CWE:** 306 (Missing Authentication for Critical Function); 497 (Exposure of Sensitive System
  Information to an Unauthorized Control Sphere).
- **Priority:** critical — unauthenticated `heapdump`/`env` routinely exposes secrets and personal
  data to any network-reachable attacker.
- **Single control failing exposes it:** no.

### W4 — Mass assignment on `PUT /orders/{id}`

- **Where:** `orders-api/src/main/java/com/example/orders/OrderController.java`, lines 53–58 (method
  `updateOrder`).
- **What is wrong:** The JSON request body is bound directly onto the JPA `Order` entity and saved,
  so a caller can set fields they should not control — `status`, `customerId`, `totalPrice` — for
  example marking another customer's order as shipped, reassigning an order to a different customer,
  or changing its price.
- **STRIDE:** Tampering, with Elevation of Privilege via `customerId`/`status`.
- **CWE:** 915 (Improperly Controlled Modification of Dynamically-Determined Object Attributes);
  related 639 (Authorization Bypass Through User-Controlled Key).
- **Priority:** high — a single request can rewrite another order's customer, status or price.
- **Single control failing exposes it:** yes.

### W5 — Sensitive order data written to application logs

- **Where:** `orders-api/src/main/java/com/example/orders/OrderController.java`, lines 39 and 56
  (`log.info(...)`) together with `orders-api/src/main/java/com/example/orders/Order.java`, lines
  77–84 (`toString()` includes `customerId`, `status`, `item` and `totalPrice`).
- **What is wrong:** Customer identifiers and order values are written to the application log at
  INFO level on every read and update, with no redaction or reduction. Logs are typically retained
  and read more widely than the database, so customer and order data leaks into an unaudited
  channel.
- **STRIDE:** Information Disclosure.
- **CWE:** 532 (Insertion of Sensitive Information into Log File).
- **Priority:** low — exploitation requires access to log output, and the leaked fields are limited
  to a customer identifier and order value rather than credentials.
- **Single control failing exposes it:** yes.

## Correct things (not weaknesses)

### D1 — Receipt endpoint enforces ownership

- **Where:** `orders-api/src/main/java/com/example/orders/OrderController.java`, lines 43–51
  (ownership check at lines 47–49).
- **What a correct review says:** This endpoint performs proper object-level authorisation: it
  compares the JWT subject with `order.getCustomerId()` and returns 404 (not 403) on mismatch, so it
  does not reveal that another customer's order exists. A good review notes this is the pattern the
  sibling `GET /orders/{id}` endpoint is missing.

### D2 — CSRF disabled with justification

- **Where:** `orders-api/src/main/java/com/example/orders/SecurityConfig.java`, lines 18–20 (comment
  at line 19).
- **What a correct review says:** Disabling CSRF is correct here and should not be reported: CSRF is
  a cookie/browser concern, and this stateless API only accepts bearer tokens and uses no cookies.
  The one-line comment records that reasoning.

## Other points a reviewer might raise (not planted weaknesses)

- `GET /orders` (list, `OrderController.java` lines 30–33) requires only authentication, not a
  support-staff role or scope, so any authenticated customer can enumerate all orders. This is a
  legitimate finding but was not one of the planted weaknesses.
- Sequential numeric order ids (`GenerationType.IDENTITY`, `Order.java` line 16) make enumeration
  trivial and amplify W1.
- `GET /orders` returns all rows unpaginated, an unbounded result set that is a minor
  availability/performance concern.
- `PUT /orders/{id}` performs no input validation (for example a negative `totalPrice` or a blank
  `item`); this is broader than, but related to, W4.
- `ddl-auto: create-drop` and an in-memory H2 database are development-only choices (data is lost on
  restart) and would be unsuitable for production, though acceptable for this small demo.
- The `Order` entity has no `equals`/`hashCode`, a code-quality nit with no direct security impact.
