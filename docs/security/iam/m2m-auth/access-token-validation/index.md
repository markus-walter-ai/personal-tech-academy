# Access token validation: JWT and opaque tokens

## What it is

Token validation checks that a credential represents trusted, current access to the receiving service. A token can carry readable claims or require a lookup at its issuer.

## Overview

An issuer grants access, a caller presents the token, and a protected API validates it. The token's purpose, format, presentation method and issuance are different dimensions. A bearer token can be a JWT or an opaque value.

Start with [Level 1 Understand](levels/01-understand/index.md) (10–15 min), then [Level 2 Trace](levels/02-trace/index.md) (20–30 min). Basic HTTP is enough to start. Hands-on: [Level 4 Build](levels/04-build/index.md) implements token checks in Python (50 min), and [Level 5 Operate](levels/05-operate/index.md) covers rotation, outages and diagnosis (40 min). To compare tokens with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Small example (fictional)

Billing Service presents a signed five-minute read token. Order Service validates the issuer, signature, intended recipient, expiry and permission. It returns order 42 if all checks pass. An opaque token can require a trusted server lookup instead.

## Sources

[RFC 7519: JWT](https://www.rfc-editor.org/rfc/rfc7519) (2015); [RFC 8725: JWT security BCP](https://www.rfc-editor.org/rfc/rfc8725) (2020); [RFC 6750: Bearer](https://www.rfc-editor.org/rfc/rfc6750); [RFC 7662: introspection](https://www.rfc-editor.org/rfc/rfc7662); [RFC 8705: certificate-bound tokens](https://www.rfc-editor.org/rfc/rfc8705); [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html). Consulted 2026-12-09.
