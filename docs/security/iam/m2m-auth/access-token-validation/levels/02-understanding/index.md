# Access token validation: JWT and opaque tokens — Understanding

## What it is

Token validation checks that a credential represents trusted, current access to the receiving service. A token can carry readable claims or require a lookup at its issuer.

## Overview

An issuer grants access, a caller presents the token, and a protected API validates it. The token's purpose, format, presentation method and issuance are different dimensions. A bearer token can be a JWT or an opaque value.

**Goal:** Trace signature and claim checks, key rotation, introspection and sender-constrained token boundaries. **Time:** 20–30 min. Level 1 is recommended. No installation; conceptual examples only.

## Worked example: verify a signed JWT

This is a fictional local validation scenario. Billing calls Order Service using a five-minute access token issued by a trusted server. The API trusts only the configured issuer and key set.

!!! note "Definition: Signature and claims"

    A signature allows a verifier to check origin and integrity using a trusted verification key. A claim is a statement in a token, such as expiry or intended recipient.

A compact signed JWT normally has three parts: encoded header, encoded payload and signature. JSON Web Signature (JWS) protects the signed data. JSON Web Encryption (JWE) provides confidentiality and is a different representation. The examples below are decoded illustrative fields, not complete tokens.

```json
{"alg":"RS256","kid":"key-1","typ":"at+jwt"}
```
```json
{"iss":"https://issuer.example.invalid","sub":"billing-service",
 "aud":"order-service","iat":1800000000,"exp":1800000300,
 "scope":"orders.read","client_id":"billing-service","jti":"example-42"}
```

RS256 denotes an RSA signature algorithm using SHA-256. The issuer signs the encoded header and payload with its private key. The receiver uses the corresponding public key. A JSON Web Key Set (JWKS) lists verification keys; kid identifies a candidate key. The API uses a configured trusted key source, never a URL chosen by the token.

```mermaid
sequenceDiagram
    participant A as Authorization Server
    participant B as Billing Service
    participant O as Order Service
    A-->>B: Signed access token
    O->>A: Get configured public key set
    A-->>O: Public verification keys
    B->>O: GET with token
    O->>O: Verify signature, claims and scope
    O-->>B: 200 if authorized
```

*The API does not need the signing private key.*

Validation order: restrict algorithms and token profile; select the trusted key; verify the signature; validate issuer, audience and required time claims (including nbf if present); enforce required scope and business permission. The API must reject the wrong token type, for example an ID token. A full RFC 9068 profile has additional requirements. Do not rely on typ alone when the provider uses a different profile.

At time 1,800,000,100, the sample can be valid. At 1,800,000,301, expiry has passed. A token with audience inventory-service is invalid for order-service. A correctly signed token with only orders.write is not authorized to read.

## What happens when keys rotate?

The issuer publishes a new verification key before it begins issuing tokens signed by it. The API refreshes its key set on a controlled schedule or a bounded unknown-key lookup. Keep old verification keys for the agreed overlap while old tokens remain valid, unless compromise requires emergency removal. Key rotation is not the same as revoking every token. Avoid unlimited fetches for arbitrary kid values.

## Opaque access token: introspection

!!! note "Definition: Introspection"

    An API asks a configured authorization server whether an access token is active and which permissions it represents.

The API authenticates itself to the configured introspection endpoint, not to an arbitrary URL. The server may return active=true and scope=orders.read with other metadata. The receiver checks the intended target and permission. It denies inactive tokens.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    participant A as Authorization Server
    B->>O: Opaque access token
    O->>A: Authenticated introspection
    A-->>O: Active, resource, scope
    O->>O: Check target and permission
    O-->>B: 200 if authorized
```

*The API needs a trusted validation response.* A network outage can prevent a new lookup. A cache can reduce load but may retain stale permission state. Signed JWTs can also be introspected. Neither format automatically guarantees instant revocation.

### Optional AWS mapping

Cognito issues JWTs with custom scope orders/read. API Gateway JWT authorization checks signature, issuer, audience (or client_id only when aud is absent), time claims and at least one configured route scope. Protect the route and prevent bypass. Gateway key caches can outlive a key change, so plan overlap. Object permission remains an application concern.

## Failure analysis

| Result | Check |
| --- | --- |
| 401 | Signature, expected issuer, audience, type, expiry |
| 403 | Valid credential lacks the required scope or business permission |
| Unknown kid | Key publication and controlled refresh |
| Introspection unavailable | Network, API's own credentials, timeout and cache policy |

Bearer possession is insufficient for a sender-constrained token. Certificate binding (mTLS) adds proof of the matching key. DPoP (Demonstrating Proof of Possession) adds a request-specific signed proof and replay checks. This is separate from JWT formatting. See the [mutual TLS chapter](../../../mutual-tls/index.md) for certificate proof, and the [main M2M Level 3 lab](../../../levels/03-implementation/index.md) for the existing Python validation tests.

## Check your understanding

What should happen to a validly signed token intended for inventory-service?

??? question "Show the answer"

    Order Service rejects it because the audience is wrong.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Return to the [M2M technology map](../../../index.md). No independent implementation lab is claimed for this topic.

## Sources

[RFC 7519: JWT](https://www.rfc-editor.org/rfc/rfc7519) (2015); [RFC 8725: JWT security BCP](https://www.rfc-editor.org/rfc/rfc8725) (2020); [RFC 6750: Bearer](https://www.rfc-editor.org/rfc/rfc6750); [RFC 7662: introspection](https://www.rfc-editor.org/rfc/rfc7662); [RFC 9068: JWT access-token profile](https://www.rfc-editor.org/rfc/rfc9068); [RFC 9449: DPoP](https://www.rfc-editor.org/rfc/rfc9449); [RFC 8705: certificate-bound tokens](https://www.rfc-editor.org/rfc/rfc8705); [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html). Consulted 2026-12-09. Examples are conceptual, not deployed.
