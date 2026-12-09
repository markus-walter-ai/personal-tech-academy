# Access token validation: JWT and opaque tokens — Awareness

## What it is

Token validation checks that a credential represents trusted, current access to the receiving service. A token can carry readable claims or require a lookup at its issuer.

## Overview

An issuer grants access, a caller presents the token, and a protected API validates it. The token's purpose, format, presentation method and issuance are different dimensions. A bearer token can be a JWT or an opaque value.

**Goal:** Explain the difference between a bearer token, JWT and opaque token, and identify the validator. **Time:** 10–15 min. Basic HTTP; no installation.

## Worked example: two token formats for the same permission

Billing Service is the fictional caller. Order Service is the protected API. A trusted authorization server issues a five-minute credential for reading order 42.

!!! note "Definition: JWT and opaque token"

    JSON Web Token (JWT) represents structured statements called claims. An opaque token is a value whose meaning the receiver cannot extract directly.

!!! note "Definition: Bearer"

    A bearer token can be presented by anyone who possesses it. The receiver still checks validity and permissions.

The caller uses either format in the same kind of HTTP request. This is a placeholder:

```http
Authorization: Bearer EXAMPLE_TOKEN
```

A signed JWT can be checked with a trusted verification key. An opaque token can be checked by asking a trusted token service about its status.

```mermaid
flowchart TD
    B[Billing Service] -->|Bearer token| O[Order Service]
    O --> T{Token validation}
    T -->|Signed JWT| J[Verify signature and claims]
    T -->|Opaque| I[Ask trusted token service]
    J --> P[Check read permission]
    I --> P
```

*These are example validation paths, not a rule that JWTs must be local.* Both must check permission. If the credential is valid for Order Service and grants read access, the response is 200. If it is expired, the API rejects it.

### Optional AWS mapping

A Cognito-issued signed token can be verified by an API Gateway HTTP API JWT authorizer. It checks issuer, the configured audience rule, time and route scope before forwarding. The application still decides which orders the caller may read. This authorizer is not a general opaque-token introspection service.

## Limits

JWT is a format, not a guarantee of security. Encoding is not encryption. A signature is not authorization. A bearer token may be copied while valid. Use HTTPS and short lifetimes.

## Check your understanding

Can a bearer token be opaque?

??? question "Show the answer"

    Yes. Bearer describes presentation; opaque describes the representation.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Continue to [Level 2](../02-understanding/index.md).

## Sources

[RFC 7519: JWT](https://www.rfc-editor.org/rfc/rfc7519) (2015); [RFC 8725: JWT security BCP](https://www.rfc-editor.org/rfc/rfc8725) (2020); [RFC 6750: Bearer](https://www.rfc-editor.org/rfc/rfc6750); [RFC 7662: introspection](https://www.rfc-editor.org/rfc/rfc7662); [RFC 8705: certificate-bound tokens](https://www.rfc-editor.org/rfc/rfc8705); [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html). Consulted 2026-12-09. Examples are conceptual, not deployed.
