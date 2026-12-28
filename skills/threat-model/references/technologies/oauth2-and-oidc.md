---
ownership: authored
---

# OAuth 2.0, OpenID Connect and JWT

Read this when the system acts as an OAuth 2.0 client, resource server or authorisation server, uses
OpenID Connect for sign-in, or accepts JSON Web Tokens. The normative source for OAuth 2.0 security
is [RFC 9700][rfc9700], the OAuth 2.0 Security Best Current Practice (January 2025); for JWTs, [RFC
8725][rfc8725].

## Contents

- Modelling the roles
- Clients
- Resource servers
- Tokens in the browser
- JWT validation
- Evidence to collect

## Modelling the Roles

Draw the user agent, the client, the authorisation server and each resource server as separate
elements, with the redirect and token flows between them as data flows. The authorisation server is
usually a supplier: record its configuration (allowed redirect URIs, grant types, token lifetimes,
client authentication) as assumptions unless it is in the repository.

## Clients

From RFC 9700:

| Requirement                                                                                                    | RFC 9700 | Threat if missing                                     |
| -------------------------------------------------------------------------------------------------------------- | -------- | ----------------------------------------------------- |
| Use the authorisation code grant; do not use the implicit grant (response type `token`)                        | 2.1.2    | Tokens leak through the browser history and referrers |
| Do not use the resource owner password credentials grant                                                       | 2.4      | The client handles the user's password                |
| Public clients use PKCE with `S256`; confidential clients should too                                           | 2.1.1    | Authorisation code injection and interception         |
| The authorisation server matches redirect URIs exactly                                                         | 2.1      | Codes and tokens sent to an attacker's URI            |
| Prevent CSRF with PKCE, or with a one-time `state` bound to the user agent                                     | 2.1      | An attacker's code logs the victim into their account |
| A client using more than one authorisation server checks the `iss` parameter (RFC 9207) and aborts on mismatch | 2.1      | Mix-up: one server's code sent to another             |
| Refresh tokens for public clients are sender-constrained or rotated                                            | 2.2.2    | A stolen refresh token gives indefinite access        |
| No open redirectors on the client or the authorisation server                                                  | 2.1      | Codes and tokens forwarded to an attacker             |

With OpenID Connect, validate the ID token's issuer, audience (the client's own ID), expiry and
`nonce`. An ID token tells the client who signed in; it is not an access token, and an API must not
accept one as such.

## Resource Servers

- Reject a token not meant for this server: validate the audience. RFC 9700 makes this a MUST for
  the resource server and recommends audience-restricted tokens (section 2.3).
- Check scope for the operation, and then authorise the specific object: a valid token with the
  right scope is not permission to read another user's record (API1:2023).
- Prefer sender-constrained tokens, with mutual TLS (RFC 8705) or DPoP (RFC 9449), where the clients
  support them; a bearer token works for whoever holds it (section 2.2.1).
- Decide how revocation reaches the resource server: short access-token lifetimes, introspection, or
  both. Record the window during which a revoked token still works as a residual risk.
- In Spring Security, a JWT resource server configured with `issuer-uri` validates `iss`, `exp` and
  `nbf`, and trusts only `RS256` by default. It does not check the audience unless configured, for
  example with `spring.security.oauth2.resourceserver.jwt.audiences` or a `JwtClaimValidator`.

## Tokens in the Browser

Access and refresh tokens in `localStorage` or `sessionStorage` are readable by any script in the
page, so one cross-site scripting flaw discloses them. Prefer a backend-for-frontend that keeps
tokens on the server and gives the browser an `HttpOnly`, `Secure`, `SameSite` session cookie; that
cookie then needs CSRF protection. Record the choice and its trade-off in the threat model.

## JWT Validation

From RFC 8725:

- Fix the accepted algorithms in configuration and reject any other, including `none`; never take
  the algorithm from the token header alone (section 3.1).
- Use each key with one algorithm only, and do not use a human-memorable password as an HMAC key
  (sections 3.1 and 3.5).
- Validate the issuer, and that the signing key belongs to that issuer (section 3.8).
- Validate the audience whenever an issuer issues tokens for more than one recipient (section 3.9).
- Where one issuer issues several kinds of JWT, make their validation rules mutually exclusive, for
  example by explicit `typ` values, so that one kind cannot be used as another (sections 3.11 and
  3.12).
- Reject the whole token if any cryptographic check fails, including inside nested tokens (section
  3.3).

## Evidence to Collect

- The grant types, redirect URIs and PKCE settings in the client registration.
- Where the client stores tokens, and the cookie attributes of any session.
- The resource server's issuer, audience, algorithm and clock-skew configuration.
- Where scope and object-level authorisation are checked for each operation.
- Token lifetimes, refresh-token rotation, and the revocation mechanism.

## Sources

- IETF, [RFC 9700: OAuth 2.0 Security Best Current Practice][rfc9700]
- IETF, [RFC 8725: JSON Web Token Best Current Practices][rfc8725]
- IETF, [RFC 9207: Authorization Server Issuer Identification][rfc9207] and [RFC 9449:
  DPoP][rfc9449]
- OpenID Foundation, [OpenID Connect Core 1.0][oidc]
- Spring Security, [OAuth 2.0 resource server JWT][spring-jwt]
- OWASP, [OAuth 2.0 Cheat Sheet][owasp-oauth]

[rfc9700]: https://www.rfc-editor.org/rfc/rfc9700.html
[rfc8725]: https://www.rfc-editor.org/rfc/rfc8725.html
[rfc9207]: https://www.rfc-editor.org/rfc/rfc9207.html
[rfc9449]: https://www.rfc-editor.org/rfc/rfc9449.html
[oidc]: https://openid.net/specs/openid-connect-core-1_0.html
[spring-jwt]:
  https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html
[owasp-oauth]: https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html
