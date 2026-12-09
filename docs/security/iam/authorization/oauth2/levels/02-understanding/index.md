# OAuth 2.0 — Understanding

## What it is

OAuth separates client authentication, authorization and the use of an access token. This chapter explains the machine-to-machine Client Credentials grant in depth. It does not require user login or a redirect.

## Overview

Register a client, select how it proves its identity, request an access token, and use that token at the API. These are separate decisions. The grant describes how access is obtained; client authentication proves which client requests it; bearer or key-bound presentation describes how the API receives it.

**Goal:** trace the real token exchange, distinguish client authentication methods, explain lifecycle and diagnose errors. **Time:** 25–35 min. Level 1 recommended. No installation; conceptual examples only.

## Worked example: one grant, two requests

Billing Service is a fictional confidential client. Order Service protects order 42. A confidential client can protect its credentials. The authorization server registers billing-service, assigns the requested read scope and selects a supported client authentication method.

### Request 1: obtain an access token

The token endpoint is the authorization server interface that accepts token requests. In this example the server supports HTTP Basic client authentication. The placeholder in the header represents the form-encoded client ID and secret joined by a colon and then Base64 encoded. The body requests the grant and permission.

```http
POST /token HTTP/1.1
Host: issuer.example.invalid
Authorization: Basic ENCODED_CLIENT_CREDENTIALS
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=orders.read
```

Use HTTPS, never send real client credentials in logs, and use a supported OAuth library. The authorization server checks the client, the grant and the requested scope. The granted scope may be narrower according to policy; the caller must not assume it received all requested permissions.

Illustrative response:

```json
{"access_token":"EXAMPLE_TOKEN","token_type":"Bearer",
 "expires_in":300,"scope":"orders.read"}
```

The issuer has granted a token valid for 300 seconds. A refresh token is normally not returned for Client Credentials. The client requests another access token when needed.

### Request 2: call the resource server

```http
GET /orders/42 HTTP/1.1
Host: orders.example.invalid
Authorization: Bearer EXAMPLE_TOKEN
```

The resource server checks the token's validity, intended recipient and read permission. If all checks pass, the illustrative result is HTTP 200 and order 42. A delete request without delete permission fails.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization Server
    participant O as Order Service
    B->>A: Authenticate and request client_credentials
    A-->>B: Access token, 300 s, orders.read
    B->>O: GET order 42 with access token
    O->>O: Validate token and permission
    O-->>B: 200, order 42
```

*The original client credential never needs to reach Order Service in this design.* The issuer's token validation contract is covered in the [token validation chapter](../../../../m2m-auth/access-token-validation/index.md).

## How does the client prove its identity?

| Method | What the client presents | What the issuer checks |
| --- | --- | --- |
| client_secret_basic | Client ID and secret via Basic header | Registered client and secret |
| client_secret_post | Client ID and secret in form body | Registered client and secret; avoid logging form fields |
| private_key_jwt | A short-lived signed client assertion | Trusted client public key, client identity, audience, time and replay policy |
| Mutual TLS | Certificate and private-key proof during TLS | Certificate trust and client registration |

A client assertion is a statement signed by a client to prove identity to the authorization server. It is not the access token. Asymmetric authentication methods such as private_key_jwt and mTLS avoid storing a shared private signing secret at the issuer; prefer them where feasible and supported.

### Technical detail: private_key_jwt

The client signs a JWT with its own private key. The authorization server verifies the signature using the registered public key. An illustrative assertion has iss and sub set to billing-service, aud set to the configured authorization-server issuer identifier, and a short expiry. A unique jti can support replay prevention according to the agreed profile. The client sends the assertion at the token endpoint as its client authentication proof, not as the resulting API credential.

RFC 10070 (November 2026) updates RFC 7523: for JWT client authentication, the audience must be only the authorization server's issuer identifier, not its token endpoint URL. The explicit typ client-authentication+jwt is recommended. Existing products may use older profiles; verify implementation support before migration. Do not weaken audience checking to make incompatible profiles work.

The client authentication method and grant remain independent. Client Credentials can use a shared secret, certificate or signed assertion, depending on server support.

## Token lifecycle and failure handling

Assume a token is obtained at 10:00 and expires at 10:05. Reuse it for its intended API and scope. Refresh before expiry using a small safety margin and the issuer's documented lifetime. Avoid a new token request for every API call. Protect the cache and prevent concurrent callers from creating a burst of refresh requests. A changed scope or target may require a different token.

Disabling a client prevents future authorized token issuance. Previously issued tokens can remain valid until expiry unless the receiving system applies effective revocation checks.

| Failure | First check |
| --- | --- |
| invalid_client at token endpoint | Client authentication method, credential and registration |
| invalid_scope | Requested and registered permission |
| 401 from resource API | Expiry, trusted issuer, audience, signature and token profile |
| 403 from resource API | Granted scope and business permission |
| Token endpoint outage | Timeout, bounded backoff and still-valid cached token |

Do not retry 403 repeatedly or replace the workload identity with an employee account. The password grant must not be used under RFC 9700; implicit flow is discouraged. Authorization Code with PKCE (Proof Key for Code Exchange) is intended for interactive authorization, not a substitute for unattended Client Credentials.

### Optional AWS mapping

Cognito issues an access token for a confidential app client with custom resource-server scope orders/read. API Gateway HTTP API JWT authorizer checks the configured issuer, audience (or client_id when aud is absent), time claims and required route scope. Protect the route and backend from bypass. The application still enforces access to order 42.

```mermaid
flowchart TD
    C[Amazon Cognito] -->|Access token| B[Billing Service]
    B -->|GET with token| G[API Gateway JWT authorizer]
    G -->|Verified read request| O[Order Service]
```

*The mapping preserves the same two requests.* This does not claim that Cognito supports every listed client authentication method. Verify supported features before choosing one. For a live local identity-provider extension, use the [Keycloak example](../../../../m2m-auth/levels/03-implementation/units/keycloak-integration.md); that integration remains untested.

## Check your understanding

If a client obtains a valid token with orders.read, can it delete an order? Is the client secret sent to the API?

??? question "Show the answer"

    No. The API enforces the operation's permission. The client secret authenticates to the authorization server; the access token goes to the API.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Return to the [M2M map](../../../../m2m-auth/index.md) for alternatives.

## Sources

[RFC 6749: OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749), sections 2–5 (2012); [RFC 6750: Bearer tokens](https://www.rfc-editor.org/rfc/rfc6750); [RFC 9700: Security BCP](https://www.rfc-editor.org/rfc/rfc9700) (2025); [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html); [RFC 7523: JWT client assertions](https://www.rfc-editor.org/rfc/rfc7523), as updated by [RFC 10070](https://www.rfc-editor.org/info/rfc10070/) (November 2026); [Cognito resource servers and M2M](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html); [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html). Consulted 2026-12-09.

All values are illustrative. No live token endpoint or cloud deployment was executed.
