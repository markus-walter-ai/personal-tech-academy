# Access token validation: Understand

## What it is

An access token is only useful if the receiving API can trust it. Token validation decides this. Is the token genuine, still valid and meant for this API? Does it allow the request? Tokens come in different formats, and the API checks them in different ways. This lesson sorts out the terms that are often mixed up.

!!! tip "Key idea"

    The API trusts a token only after checking issuer, audience, expiry and rights.

## Overview

```mermaid
flowchart LR
    I[Issuer] -->|issues| B[Caller]
    B -->|presents| O[API]
    class I authority
    class B caller
    class O service
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Who takes part?* The issuer creates the token, the caller presents it, the API validates it.

**Your path through this lesson** (15 minutes, no installation needed)

1. Who checks a token? (3 min)
2. What do JWT and opaque mean? (4 min)
3. What does bearer mean? (4 min)
4. How does the API check each format? (4 min)

You need only general knowledge of HTTP. **Example used in this lesson:** Billing Service sends a 5-minute token to read order 42 from Order Service.

## Step 1: Who checks a token?

!!! tip "Key idea"

    The protected API, or a trusted gateway in front of it, checks every token before it answers.

!!! note "Definition: Issuer"

    The issuer is the trusted server that creates and signs tokens. **Example:** `https://auth.example.com`, an authorization server.

| Party | Job |
|---|---|
| issuer | creates the token with claims and a signature |
| caller | presents the token with each request |
| API or gateway | validates the token and the permission |

*Who does what?* Only the API side decides whether a request is allowed.

??? question "Quick check: Who checks an access token?"

    The protected API, or a trusted gateway in front of it. It checks validity, target and permission.

## Step 2: What do JWT and opaque mean?

!!! tip "Key idea"

    A JWT carries readable signed statements, while an opaque token is a random string that only the issuer understands.

!!! note "Definition: JSON Web Token (JWT)"

    A JWT is a signed token format with readable statements called claims. **Example:** `"aud": "order-service"`.

!!! note "Definition: Opaque token"

    An opaque token is a random-looking string. The API cannot read anything from it and must ask the issuer.

A real JWT, generated for this lesson, has three Base64 parts separated by dots:

```text title="Encoded JWT: three Base64 parts"
eyJhbGciOiJSUzI1NiIsImtp…     header, 59 characters
.eyJpc3MiOiJodHRwczovL2F1…    payload, 171 characters
.dpoa1HJelEB9-pvW…            signature, 342 characters
```

Decoded, the header reads `{"alg": "RS256", "kid": "key-1", "typ": "at+jwt"}`.

| | JWT | Opaque token |
|---|---|---|
| looks like | `eyJhbGci…` (three parts) | `8f3a9c…` |
| API can read | the claims | nothing |
| API checks by | verifying the signature | asking the issuer |

*How do the formats differ?* In what the API can read without help.

??? question "Quick check: Is the content of a JWT secret?"

    No. A signed JWT is only encoded. Anyone who holds it can read the claims.

## Step 3: What does bearer mean?

!!! tip "Key idea"

    Bearer describes how a token is used: whoever holds it can present it, whatever its format.

!!! note "Definition: Bearer token"

    A bearer token works for anyone who presents it. The API does not ask for any further proof.

```http title="HTTP request: API call with a bearer token"
GET /orders/42 HTTP/1.1
Authorization: Bearer EXAMPLE_TOKEN
```

| Question | Answer for the example token |
|---|---|
| purpose | access token (grants API access) |
| format | JWT or opaque |
| presentation | bearer |

*Which question does each term answer?* Purpose, format and presentation are separate. One token can be an access token, a JWT and a bearer token at once.

!!! warning "A copied bearer token works"

    Until it expires, a stolen bearer token works for the thief. Short lifetimes and HTTPS limit the risk.

??? question "Quick check: Can a bearer token be opaque?"

    Yes. Bearer describes presentation; opaque describes the format.

## Step 4: How does the API check each format?

!!! tip "Key idea"

    A JWT is checked locally with the issuer's public key; an opaque token is checked by asking the issuer.

```mermaid
flowchart TD
    T[Token arrives] --> F{Format?}
    F -->|JWT| J[Verify signature<br/>and claims]
    F -->|opaque| Q[Ask the issuer]
    J --> P[Check permission]
    Q --> P
    class P ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Which path does each format take?* Both paths end in the same permission check.

If the token is valid for Order Service and grants read access, the answer is 200. If it has expired, the API rejects it with 401.

=== "Generic"

    The API library verifies JWTs locally and calls the issuer for opaque tokens.

=== "AWS"

    An API Gateway HTTP API with a JWT authorizer verifies Cognito tokens before forwarding. It does not introspect opaque tokens. The application still decides which orders a caller may read.

??? question "Quick check: Does a valid signature mean the request is allowed?"

    No. The signature proves origin. The API still checks audience, expiry and permission.

## Putting it together

```mermaid
sequenceDiagram
    participant A as Issuer
    participant B as Billing Service
    participant O as Order Service
    A-->>B: 1. access token (JWT, bearer)
    B->>O: 2. GET /orders/42 + token
    Note over O: valid? for me? not expired? allowed?
    O-->>B: 3. 200, 401 or 403
```

*What happens to a token?* It is issued, presented and validated before the API answers.

**You can now:**

- name who issues, presents and validates a token
- tell JWT from opaque and bearer from format
- explain how the API checks each format

## Check your understanding

??? question "1. Classify: a JWT access token sent as Authorization: Bearer."

    By format a JWT, by presentation a bearer token, by purpose an access token.

??? question "2. Predict: a validly signed JWT for Order Service has expired. What does the API return?"

    401. The token is genuine but no longer valid.

??? question "3. Spot the mistake: 'Our tokens are JWTs, so they are encrypted.'"

    A signed JWT is only encoded. Anyone can read it. Signing proves origin, not secrecy.

??? question "4. Why can an API not read an opaque token itself?"

    It carries no readable content. Only the issuer knows what it means.

??? question "5. Transfer: a gateway checks the token. What must the application behind it still check?"

    Business rules, for example whether this caller may read this particular order.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Trace](../02-trace/index.md): claims, the check order, key rotation, introspection and key-bound tokens.
- Related: [OAuth 2.0](../../../../authorization/oauth2/index.md) explains how the token is issued.
- Overview: [M2M Authentication](../../../index.md)

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 7519, JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519)
- [RFC 8725, JWT best current practice](https://www.rfc-editor.org/rfc/rfc8725)
- [RFC 6750, Bearer token usage](https://www.rfc-editor.org/rfc/rfc6750)
- [RFC 7662, Token introspection](https://www.rfc-editor.org/rfc/rfc7662)
- [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)
