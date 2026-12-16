# orders-api

The orders service is a small REST API that lets customers place and read their own orders and lets
support staff list every order in the system. It runs as an OAuth2 resource server: callers present
a JWT bearer token, and the subject claim of that token identifies the customer. Orders are kept in
an in-memory H2 database that is reset every time the service restarts.

To run it locally, build with `gradle build` and start the jar with
`java -jar build/libs/orders-api-0.0.1-SNAPSHOT.jar`, or run `gradle bootRun`. The service listens
on port 8080. The JWT issuer is read from `spring.security.oauth2.resourceserver.jwt.issuer-uri` in
`src/main/resources/application.yml`, so point it at whatever issuer your tokens come from before
using the service against a real identity provider.
