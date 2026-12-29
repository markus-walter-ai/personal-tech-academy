# OAuth 2.0: Trace

## What it is

Level 1 showed the two requests of Client Credentials. This level traces them with real data. You see how the client proves its identity, how long a token lives and what each error means. Finally you see what changes when a user and a service both matter, and which grant fits which case.

!!! tip "Key idea"

    Getting a token, proving the client and using the token are three separate decisions.

## Overview

```mermaid
flowchart TD
    G[Grant: how access<br/>is obtained] --> T[Token]
    CA[Client authentication:<br/>how the client proves itself] --> T
    T --> P[Presentation:<br/>bearer or key-bound]
    class T authority
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
```

*Which decisions make up an OAuth setup?* The grant and the client authentication produce a token; the presentation decides how the API receives it.

**Your path through this lesson** (40 minutes, no installation needed)

1. What exactly is sent to get a token? (7 min)
2. How does the client prove its identity? (8 min)
3. How long does a token live, and what can fail? (8 min)
4. What if a user and a service both matter? (10 min)
5. Which grant fits which case? (5 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** Billing Service, a confidential client, reads order 42 from Order Service.

## Step 1: What exactly is sent to get a token?

!!! tip "Key idea"

    The client posts grant type and scope to the token endpoint and gets a token with lifetime and granted scope.

!!! note "Definition: Token endpoint"

    The token endpoint is the address of the authorization server that issues tokens. **Example:** `https://auth.example.com/token`

```http title="HTTP request: token request with client credentials"
POST /token HTTP/1.1
Host: auth.example.com
Authorization: Basic YmlsbGluZzpFWEFNUExFX1NFQ1JFVA==
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=orders.read
```

```json title="HTTP response body: the access token (JSON)"
{"access_token": "EXAMPLE_TOKEN", "token_type": "Bearer",
 "expires_in": 300, "scope": "orders.read"}
```

| Field | Meaning |
|---|---|
| `access_token` | the token to send to the API |
| `token_type` | how to present it (`Bearer`) |
| `expires_in` | lifetime in seconds |
| `scope` | what was granted, maybe less than requested |

*What does the response tell the client?* Use the granted scope, not the requested one. Client Credentials normally returns no refresh token.

??? question "Quick check: The client asked for orders.read orders.write and got scope orders.read. What may it do?"

    Only read. The server granted less than requested, and the API will enforce that.

## Step 2: How does the client prove its identity?

!!! tip "Key idea"

    A client proves itself with a secret, a signed assertion or a certificate; key pairs avoid a shared secret.

| Method | Client sends | Shared secret at server? |
|---|---|---|
| `client_secret_basic` | ID and secret in the Basic header | yes |
| `client_secret_post` | ID and secret in the form body | yes |
| `private_key_jwt` | a short JWT signed with its private key | no |
| mutual TLS | certificate and key proof in the handshake | no |

*Which methods exist?* The first two share a secret; the last two use a key pair.

!!! note "Definition: Client assertion"

    A client assertion is a short-lived JWT that the client signs to prove its identity to the authorization server. It is not an access token.

With `private_key_jwt`, the client signs a short JWT and sends it instead of a secret. Decoded, a real assertion looks like this:

```json title="Decoded JWT: client assertion header and payload"
{"alg": "RS256", "typ": "client-authentication+jwt", "kid": "billing-1"}
{"iss": "billing", "sub": "billing", "aud": "https://auth.example.com",
 "iat": 1800000000, "exp": 1800000060, "jti": "b7e2c1"}
```

```http title="HTTP request: token request with private_key_jwt"
POST /token HTTP/1.1
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=orders.read
&client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer
&client_assertion=eyJhbGciOiJSUzI1NiIs…
```

The server verifies the signature with Billing's registered public key and rejects a reused `jti`. RFC 10070 (November 2026) updates RFC 7523. The audience must be the authorization server's issuer identifier, not the token endpoint URL. Check that your product supports this profile.

??? question "Quick check: What is the difference between a client assertion and an access token?"

    The assertion proves the client's identity to the authorization server. The access token grants access at the API.

## Step 3: How long does a token live, and what can fail?

!!! tip "Key idea"

    Reuse a token until shortly before it expires, and read each error as a pointer to one specific check.

A token obtained at 10:00 with `expires_in: 300` expires at 10:05. The client caches it and requests a new one a little earlier. It does not request a token for every API call.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization server
    participant O as Order Service
    B->>A: 1. 10:00 token request
    A-->>B: 2. token until 10:05
    B->>O: 3. 10:01 to 10:04 calls with same token
    B->>A: 4. 10:04 new token request
```

*When does the client ask for a new token?* Shortly before expiry, not for every call.

| Error | First check |
|---|---|
| `invalid_client` at the token endpoint | client authentication method, credential, registration |
| `invalid_scope` | requested scope vs. registered rights |
| 401 from the API | expiry, issuer, audience, signature |
| 403 from the API | granted scope, business rule |
| token endpoint down | bounded backoff, still-valid cached token |

*Which check does each error point to?* Errors at the token endpoint concern the client; errors at the API concern the token.

!!! warning "Disabling a client does not kill issued tokens"

    After you disable a client, it gets no new tokens. Tokens already issued stay valid until they expire, unless the API checks revocation.

??? question "Quick check: A token was issued at 10:00 for 300 seconds. At 10:06 the API returns 401. What should the client do?"

    Request a fresh token. The old one expired at 10:05.

## Step 4: What if a user and a service both matter?

!!! tip "Key idea"

    An app-only token never carries a user, so user-specific access needs a delegated token issued for the target API.

Alice asks Customer Backend to read invoice 42 from Billing Service. Alice may read invoice 42, but not invoice 99. A Client Credentials token of Customer Backend says nothing about Alice.

!!! note "Definition: Token exchange"

    Token exchange (RFC 8693) lets a service trade a user's token for a new token for another API. The new token can name both the user and the acting service.

```mermaid
sequenceDiagram
    participant C as Customer Backend
    participant A as Authorization server
    participant B as Billing Service
    C->>A: 1. exchange Alice's token, audience billing
    A-->>C: 2. new token: sub alice, act customer-backend
    C->>B: 3. GET /invoices/42 + new token
    B-->>C: 4. 200 (Alice owns invoice 42)
```

*How does the user context reach Billing?* The authorization server issues a new token for Billing that names Alice as subject and Customer Backend as actor.

The exchange request in step 1 is a normal token request with these form fields, shown one per line:

```text title="Form fields: token exchange request"
grant_type=urn:ietf:params:oauth:grant-type:token-exchange
subject_token=EXAMPLE_ALICE_TOKEN
subject_token_type=urn:ietf:params:oauth:token-type:access_token
audience=billing-service
scope=invoices.read
```

```json title="Decoded token payload: delegated token for Billing Service"
{"sub": "alice", "act": {"sub": "customer-backend"},
 "aud": "billing-service", "scope": "invoices.read", "exp": 1800000300}
```

Billing verifies the token and then checks that Alice owns the invoice. The same token gives no access to invoice 99. Not every provider supports token exchange; Microsoft Entra offers a similar, provider-specific On-Behalf-Of flow.

For the full flow with an agent, an MCP server and downscoping, read [Token exchange and downscoping](../../token-exchange.md).

??? question "Quick check: Can Customer Backend use its own Client Credentials token to read any invoice for Alice?"

    No. That token carries only the service's own access. Billing cannot see Alice, and a broad service token invites the confused deputy problem.

## Step 5: Which grant fits which case?

!!! tip "Key idea"

    Machines use Client Credentials, user apps use Authorization Code with PKCE, and the password and implicit grants are out.

| Case | Grant |
|---|---|
| job or service acting for itself | Client Credentials |
| web or mobile app acting for a user | Authorization Code with PKCE |
| service acting for a user at another API | token exchange, if supported |
| password grant, implicit grant | do not use (RFC 9700) |

*Which grant for which situation?* Pick by who acts and for whom.

=== "Generic"

    Any standards-compliant authorization server supports Client Credentials. Check token exchange support separately.

=== "AWS"

    Amazon Cognito issues Client Credentials tokens to confidential app clients with custom scopes. An API Gateway JWT authorizer checks issuer, audience, expiry and route scope. Cognito does not imply support for every client authentication method or for token exchange.

??? question "Quick check: Why is Authorization Code with PKCE not a replacement for Client Credentials?"

    It needs an interactive user. An unattended job has no user to sign in.

## Putting it together

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization server
    participant O as Order Service
    B->>A: 1. private_key_jwt assertion, client_credentials
    A-->>B: 2. token, 300 s, orders.read
    B->>O: 3. GET /orders/42 + token (cached)
    O-->>B: 4. 200, or 401 / 403 with a reason
```

*How do the decisions fit together?* Grant and client authentication produce the token; the client reuses it until it nearly expires.

**You can now:**

- write a token request and read every response field
- compare client authentication methods
- plan token caching and read token and API errors
- explain why user context needs a delegated token
- choose the grant for a case

## Check your understanding

??? question "1. Which client authentication methods avoid a shared secret at the authorization server?"

    `private_key_jwt` and mutual TLS. Both use a key pair; the server stores only the public part.

??? question "2. A user token targets Customer Backend. Billing requires its own audience and user authorization. Does a Client Credentials token preserve the user?"

    No. An app-only token has no user. Obtain a delegated token for Billing, for example by token exchange. Or combine a Billing-valid user token with separate service authentication.

??? question "3. Spot the mistake: a client requests a new token before every API call."

    It overloads the authorization server and adds latency. Cache the token until shortly before it expires.

??? question "4. Predict: an admin disables Billing's client at 10:02. Billing holds a token until 10:05. What happens at 10:03?"

    The API still accepts the token, unless it checks revocation. From 10:05 Billing gets no new token.

??? question "5. Transfer: how would you authenticate a confidential client without sharing a signing secret?"

    Use `private_key_jwt` or mutual TLS where supported. Register the public key or certificate identity and validate the proof per the protocol.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Related: [Token validation, Trace](../../../../m2m-auth/access-token-validation/levels/02-trace/index.md) explains the API side.
- Hands-on: [Token validation, Build](../../../../m2m-auth/access-token-validation/levels/04-build/index.md) with an optional real Keycloak issuer.
- Overview: [M2M Authentication, Decide](../../../../m2m-auth/levels/03-decide/index.md)

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 6749, OAuth 2.0, sections 2 to 5](https://www.rfc-editor.org/rfc/rfc6749)
- [RFC 7523, JWT client authentication](https://www.rfc-editor.org/rfc/rfc7523), as updated by [RFC 10070](https://www.rfc-editor.org/info/rfc10070/)
- [RFC 8693, OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693)
- [RFC 9700, OAuth 2.0 security best current practice](https://www.rfc-editor.org/rfc/rfc9700)
- [Microsoft identity platform: On-Behalf-Of flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow)
- [Amazon Cognito resource servers and M2M](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html)
- [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)
