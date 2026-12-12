# OAuth 2.0 — Trace

## What it is

OAuth separates client authentication, authorization and the use of an access token. This chapter explains the machine-to-machine Client Credentials grant in depth. It does not require user login or a redirect.

## Overview

Register a client, select how it proves its identity, request an access token, and use that token at the API. These are separate decisions. The grant describes how access is obtained; client authentication proves which client requests it; bearer or key-bound presentation describes how the API receives it.

**Goal:** trace the real token exchange, distinguish client authentication methods, explain lifecycle and diagnose errors. **Time:** 35–45 min, including optional delegation detail. Level 1 recommended. No installation; conceptual examples only.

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

*The mapping preserves the same two requests.* This does not claim that Cognito supports every listed client authentication method. Verify supported features before choosing one. For a live local identity-provider extension, use the [Keycloak example](../../../../m2m-auth/access-token-validation/levels/04-build/units/keycloak-integration.md); that integration remains untested.

## Delegated access: when the user and service both matter

Client Credentials is not a user-token forwarding flow. In the previous example Billing acts for itself. Now consider a different fictional case. Alice asks Customer Backend to read invoice 42 from Billing Service. Alice can read her own invoice, but not invoice 99. Customer Backend also has an independent service identity.

### Start with the simplest valid design

Customer Backend can forward the user's existing access token only if that token is intended for Billing Service and forwarding is allowed. A token issued for Customer Backend alone fails Billing's audience check. Audience (aud) identifies the intended recipient. A bearer token by itself does not prove the immediate service's identity.

A separate mTLS connection can authenticate Customer Backend to Billing. Billing can then validate a user token intended for it and check the service and user permissions. If the connection terminates at a proxy, Billing must obtain the authenticated caller identity through a protected, trusted boundary.

### OAuth Token Exchange (RFC 8693)

!!! note "Definition: Delegation and impersonation"

    Delegation preserves the distinction between the subject and an authorized actor acting for that subject. Impersonation allows the actor to act as the subject without necessarily exposing the actor separately to the receiver.

Customer Backend authenticates to the authorization server. It submits a subject token (Alice's token) and, in this illustrative delegation profile, an actor token (a trusted token representing Customer Backend). An actor token is optional in the general protocol, but the issuer must establish the actor and delegation policy before issuing a token with that meaning.

```mermaid
sequenceDiagram
    participant U as Alice's app
    participant C as Customer Backend
    participant A as Authorization Server
    participant B as Billing Service
    U->>C: User token for Customer Backend
    C->>A: Client authentication and token exchange
    A->>A: Validate subject, actor and delegation policy
    A-->>C: New delegated token for Billing
    C->>B: GET /invoices/42 with new token
    B->>B: Verify token, actor, scope, invoice ownership
    B-->>C: 200 if authorized
    C-->>U: Invoice 42
```

*The issuer creates a new credential for the downstream API.* The following is an illustrative HTTPS form request. Each field is shown on its own line for readability; a real form must use proper URL encoding and ampersands. All credential values are placeholders. The client uses its configured authentication method in addition to the exchange parameters.

```text
grant_type=urn:ietf:params:oauth:grant-type:token-exchange
subject_token=EXAMPLE_USER_TOKEN
subject_token_type=urn:ietf:params:oauth:token-type:access_token
actor_token=EXAMPLE_ACTOR_TOKEN
actor_token_type=urn:ietf:params:oauth:token-type:access_token
audience=billing-service
scope=invoices.read
```

The issuer validates both input tokens as applicable, verifies the client, and checks whether the actor may act for the subject at the requested target. It can deny the exchange or issue narrower access. The resulting access token could contain these decoded illustrative JWT claims:

```json
{
  "iss": "https://issuer.example.invalid",
  "sub": "alice",
  "act": {"sub": "customer-backend"},
  "aud": "billing-service",
  "exp": 1800000300,
  "scope": "invoices.read"
}
```

The top-level sub identifies the subject, act identifies the current delegated actor, aud names Billing, and scope describes the granted operation. Assume the token is issued at 1,800,000,000 seconds and expires five minutes later. Billing verifies the token's signature, issuer, audience, expiry and expected profile. It enforces actor permission and Alice's access to the actual invoice. A valid token with invoices.read does not grant Alice access to invoice 99.

This is an illustrative claim set, not a complete mandatory JWT profile. Providers do not all issue act claims. The act claim records the issuer's delegation statement; it does not prove the immediate bearer or TLS peer. If the receiving policy needs proof of the presenter, use appropriate sender-constrained credentials or service authentication.

### On-Behalf-Of and limits

Microsoft Entra's On-Behalf-Of (OBO) flow is a provider-specific way for a middle-tier API to obtain a downstream user access token. Do not assume its request parameters or returned claims are identical to RFC 8693. Token exchange is not universally supported. Validate provider capabilities; the earlier Cognito M2M example does not imply support for arbitrary delegation flows.

If only an app-only token reaches Billing, Billing cannot infer Alice's identity. A trusted upstream service may enforce the user policy itself, but must not misuse its broader application permissions. This is the confused deputy risk. Use a verifiable delegation model or independent caller authentication and user context if Billing must enforce both identities. Do not attach an unsigned user ID as proof.

??? question "Quick check: Can the service obtain a Client Credentials token and call any invoice on behalf of Alice?"

    No. The app-only credential grants the service's own access. User-specific authorization must be enforced at the chosen trusted boundary. If Billing must make the user decision, it needs trustworthy user context and the applicable actor policy.

## Check your understanding

If a client obtains a valid token with orders.read, can it delete an order? Is the client secret sent to the API?

??? question "Show the answer"

    No. The API enforces the operation's permission. The client secret authenticates to the authorization server; the access token goes to the API.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Return to the [M2M map](../../../../m2m-auth/index.md) for alternatives.

## Sources

[RFC 6749: OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749), sections 2–5 (2012); [RFC 6750: Bearer tokens](https://www.rfc-editor.org/rfc/rfc6750); [RFC 9700: Security BCP](https://www.rfc-editor.org/rfc/rfc9700) (2025); [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html); [RFC 7523: JWT client assertions](https://www.rfc-editor.org/rfc/rfc7523), as updated by [RFC 10070](https://www.rfc-editor.org/info/rfc10070/) (November 2026); [Cognito resource servers and M2M](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html); [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html). Consulted 2026-12-09.

Delegation references: [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693) (2020), sections 1.1, 2 and 4.1; [Microsoft identity platform OBO](https://learn.microsoft.com/en-us/azure/active-directory/develop/active-directory-protocols-oauth-on-behalf-of). Consulted 2026-12-09. No live delegated exchange executed.

All values are illustrative. No live token endpoint or cloud deployment was executed.
