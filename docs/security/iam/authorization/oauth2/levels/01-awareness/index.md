# OAuth 2.0 — Awareness

## What it is

OAuth 2.0 lets an application obtain limited access to a protected resource. It separates the decision to grant access from the API request that uses that access.

Why? A long-term credential should not have to be sent to every receiving API. A token can instead describe restricted access and expire after a defined time.

## Overview

| Role | Responsibility |
| --- | --- |
| Client | Requests and uses access |
| Authorization server | Decides whether to issue an access token |
| Resource server | Protects resources and checks access |
| Resource owner | Party able to grant access under the system's policy |

A grant is the way a client obtains access. Client Credentials is used for a confidential client acting on its own behalf or under prearranged authorization. Authorization Code is commonly used when a user is involved.

**Goal:** explain the roles, two requests and the difference between OAuth and user login. **Time:** 10–15 min. Basic HTTP; no installation.

## Worked example: an unattended billing job

Billing Service is a fictional client. Order Service is the resource server. The authorization server has registered Billing Service and permits read access.

!!! note "Definition: Client credentials and access token"

    Client credentials prove the client's identity to the authorization server. An access token represents granted access to a protected API.

!!! note "Definition: Scope"

    A scope names a requested or granted access permission. Here, orders.read means permission to read orders.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization Server
    participant O as Order Service
    B->>A: Client authentication and read request
    A-->>B: Short-lived access token
    B->>O: GET /orders/42 with token
    O->>O: Validate token and read permission
    O-->>B: 200, order 42
```

*The first request obtains access; the second uses it.* If the token permits only reading, the API must reject a delete operation. The caller uses HTTPS for both requests. A copied bearer token can still be used while valid.

### Optional AWS mapping

Amazon Cognito can issue the read token to a confidential client with a custom scope. An API Gateway JWT authorizer checks the token and configured route scope before forwarding. The application still decides whether the caller may access that order.

## Is OAuth a login protocol?

OAuth alone does not define a standard way for an application to verify a human user's identity. OpenID Connect (OIDC) adds an identity layer and an ID token for the client. An access token serves the API instead. Do not treat an ID token as an API access token.

A background job does not need to sign in as an employee. It can obtain access using its own registered machine identity.

## Check your understanding

Which component receives the client credentials and which receives the access token?

??? question "Show the answer"

    The authorization server receives the client credentials. The resource server receives the access token.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Continue to [Level 2](../02-understanding/index.md).

## Sources

[RFC 6749: OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749), sections 2–5 (2012); [RFC 6750: Bearer tokens](https://www.rfc-editor.org/rfc/rfc6750); [RFC 9700: Security BCP](https://www.rfc-editor.org/rfc/rfc9700) (2025); [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html); [RFC 7523: JWT client assertions](https://www.rfc-editor.org/rfc/rfc7523), as updated by [RFC 10070](https://www.rfc-editor.org/info/rfc10070/) (November 2026); [Cognito resource servers and M2M](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html); [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html). Consulted 2026-12-09.
