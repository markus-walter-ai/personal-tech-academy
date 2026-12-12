# Machine-to-Machine Authentication: Trace

## What it is

Level 1 showed the idea: a caller trades its secret for a token and shows the token to the API. This level traces the same flow with real requests and real data. You follow one token from its creation to the decision of the API. At each step you learn what can go wrong and what the caller then sees.

!!! tip "Key idea"

    An API trusts a token only after it has checked the signature and every important claim, in a fixed order.

## Overview

The flow has three phases. Each phase can fail in its own way.

```mermaid
flowchart LR
    A[1. Get a token] --> B[2. Read the token]
    B --> C[3. Check the token]
    C --> D{Valid and allowed?}
    D -->|yes| E[200]
    D -->|no| F[401 or 403]
```

*Where can a request fail?* In every phase: the token request, the token content or the checks.

- **Get a token:** Billing Service asks the authorization server for a token.
- **Read the token:** the token carries statements about the caller.
- **Check the token:** Order Service verifies these statements before it answers.

**Your path through this lesson** (35 minutes, no installation needed)

1. How does the caller get a token? (6 min)
2. What is inside the token? (6 min)
3. How does the API check the token? (10 min)
4. What if the API cannot read the token? (6 min)
5. What if someone copies the token? (7 min)

You need Level 1. **Example used in this lesson:** the same fictional online shop. Billing Service reads order 42 from Order Service.

## Step 1: How does the caller get a token?

!!! tip "Key idea"

    The caller sends its client ID and secret to the token endpoint and receives a short-lived access token.

Billing Service is registered at the authorization server. It has a client ID and a client secret. It asks for the scope `orders.read`.

!!! note "Definition: Token endpoint"

    The token endpoint is the address of the authorization server that issues access tokens. **Example:** `https://auth.example.com/token`

!!! note "Definition: Client Credentials grant"

    The Client Credentials grant is the OAuth 2.0 flow for an application that gets a token for itself. No user is involved.

```http
POST /token HTTP/1.1
Host: auth.example.com
Authorization: Basic YmlsbGluZzpFWEFNUExFX1NFQ1JFVA==
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=orders.read
```

The `Basic` header carries `billing:EXAMPLE_SECRET` in Base64. Base64 is an encoding, not encryption, so HTTPS is mandatory.

| Answer from the server | Meaning |
|---|---|
| 200 with `access_token`, `expires_in: 300` | token issued for 5 minutes |
| 401 `invalid_client` | wrong client ID or secret |
| 400 `invalid_scope` | the client may not request this scope |

*What can the token request return?* A token, or an error that names the reason.

Deep dive: [OAuth 2.0, Level 2](../../../authorization/oauth2/levels/02-trace/index.md) shows other ways to authenticate the client. One example is a signed assertion instead of a secret.

??? question "Quick check: The server answers 400 invalid_scope. What should Billing Service change?"

    Its requested scope. The client is known, but it is not allowed to request that scope.

## Step 2: What is inside the token?

!!! tip "Key idea"

    A JWT access token carries signed claims: issuer, caller, target API, lifetime and rights.

Most authorization servers issue JSON Web Tokens. A JWT has three parts, separated by dots: header, payload and signature.

!!! note "Definition: JSON Web Token (JWT)"

    A JWT is a compact, signed token format. Anyone can decode its content. Only the signature proves who created it and that nobody changed it.

!!! note "Definition: Claim"

    A claim is one statement inside a token. **Example:** `"aud": "order-service"` states which API the token is for.

Decoded, the example token looks like this:

```json
{"alg": "RS256", "kid": "key-2026-12", "typ": "at+jwt"}
{
  "iss": "https://auth.example.com",
  "sub": "billing-service",
  "aud": "order-service",
  "iat": 1800000000,
  "exp": 1800000300,
  "scope": "orders.read"
}
```

| Claim | Question it answers |
|---|---|
| `iss` | Who issued the token? |
| `sub` | Who is the caller? |
| `aud` | Which API may accept it? |
| `iat`, `exp` | When was it issued, when does it expire (seconds since 1970)? |
| `scope` | What may the caller do? |
| header `kid` | Which key signed it? |

*What does each claim answer?* Together they describe caller, target, lifetime and rights.

!!! warning "Readable does not mean trusted"

    Anyone can create a token with these claims. The API may use them only after it has verified the signature.

??? question "Quick check: Is the content of a signed JWT secret?"

    No. A signed JWT is only encoded. Anyone who has it can read the claims.

## Step 3: How does the API check the token?

!!! tip "Key idea"

    The API checks the signature first, then issuer, audience, expiry and type, and the scope last.

Order Service knows its issuer, `https://auth.example.com`. It loads the issuer's public keys once and caches them.

!!! note "Definition: JSON Web Key Set (JWKS)"

    A JWKS is a list of public keys that an issuer publishes. The API uses the `kid` from the token header to pick the right key.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    participant A as Authorization server
    A-->>O: JWKS (loaded once, cached)
    B->>O: GET /orders/42 + token
    Note over O: signature, iss, aud, exp, typ
    Note over O: then scope orders.read
    O-->>B: 200, order 42
```

*Who needs which key?* The issuer signs with its private key. The API verifies with the public key from the JWKS.

The API uses a fixed list of allowed algorithms. It never takes the algorithm from the token alone. Now predict the result. The token expires at `1800000300`.

| Request | Failing check | Result |
|---|---|---|
| At `1800000100`, all claims correct | none | 200 |
| At `1800000400` | `exp` | 401 |
| `aud` is `inventory-service` | audience | 401 |
| Signed by an unknown key | signature | 401 |
| `DELETE` with scope `orders.read` | scope | 403 |

*Which check fails first?* Identity checks give 401. Only a valid token reaches the scope check, which gives 403.

Deep dive: [Token validation, Level 2](../../access-token-validation/levels/02-trace/index.md) covers key rotation and every claim in detail.

??? question "Quick check: Why does a token for inventory-service fail at Order Service?"

    Its audience names another API. Otherwise a token for one service could be replayed at another.

## Step 4: What if the API cannot read the token?

!!! tip "Key idea"

    For an opaque token, the API must ask the authorization server if the token is still active.

Some servers issue tokens that are only random strings. The API cannot read anything from them.

!!! note "Definition: Token introspection"

    Introspection is a call in which the API asks the authorization server about a token. The answer says if it is active and what it allows.

```http
POST /introspect HTTP/1.1
Host: auth.example.com
Authorization: Basic b3JkZXJzOkVYQU1QTEVfU0VDUkVU
Content-Type: application/x-www-form-urlencoded

token=EXAMPLE_OPAQUE_TOKEN
```

The answer could be `{"active": true, "scope": "orders.read", "client_id": "billing"}`. Order Service authenticates itself for this call.

| | Local JWT check | Introspection |
|---|---|---|
| Extra call per request | no | yes (or a short cache) |
| Issuer down | still works with cached keys | requests fail |
| Revoked token | valid until `exp` | rejected at once |

*What do you trade?* Speed and independence against fast revocation.

??? question "Quick check: A token was revoked one minute ago. Which approach rejects it first?"

    Introspection. A locally checked JWT stays valid until it expires.

## Step 5: What if someone copies the token?

!!! tip "Key idea"

    A bearer token works for anyone who holds it; a sender-constrained token also needs proof of a private key.

Level 1 called most access tokens bearer tokens. Whoever copies one can use it until `exp`. A short lifetime limits the damage, but does not prevent it.

!!! note "Definition: Sender-constrained token"

    A sender-constrained token is bound to a key of the caller. The API accepts it only with proof that the caller holds this key.

```mermaid
flowchart LR
    T[Copied token] --> X{Key proof?}
    X -->|bearer: not needed| Y[Accepted]
    X -->|bound: missing| N[Rejected]
```

*Why is a copied bound token useless?* The attacker has the token, but not the private key.

Two standards do this. With **mutual TLS**, the token is bound to the client certificate. With **DPoP**, the caller signs a small proof for each request:

```http
GET /orders/42 HTTP/1.1
Authorization: DPoP EXAMPLE_TOKEN
DPoP: EXAMPLE_SIGNED_PROOF_FOR_GET_/orders/42
```

Deep dive: [Mutual TLS, Level 2](../../mutual-tls/levels/02-trace/index.md) explains certificates and the handshake.

??? question "Quick check: Does a sender-constrained token replace HTTPS?"

    No. HTTPS still protects the connection. The key proof adds protection against a copied token.

## Putting it together

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization server
    participant O as Order Service
    B->>A: POST /token (client ID + secret)
    A-->>B: JWT access token, 300 s
    B->>O: GET /orders/42 + token
    Note over O: verify signature with JWKS
    Note over O: iss, aud, exp, typ, then scope
    O-->>B: 200, order 42
```

*What happens from secret to answer?* The secret buys a token. The API trusts the token only after all checks pass.

!!! info "Optional: what this looks like on AWS"

    Amazon Cognito can act as the authorization server. An API Gateway HTTP API can use a JWT authorizer. It checks signature, issuer, audience, expiry and scope before it forwards the request. Order Service still checks which orders the caller may read.

**You can now:**

- write the token request and name its three typical answers
- explain each claim in a JWT access token
- list the checks of the API in order and predict 200, 401 or 403
- compare local JWT checks with introspection
- explain why a sender-constrained token resists copying

## Check your understanding

??? question "1. Which party verifies the signature of a JWT access token, and with which key?"

    The protected API. It uses the issuer's public key from the JWKS, selected by the `kid` in the header.

??? question "2. The token has exp 1800000300. The request arrives at 1800000301. What happens?"

    Order Service returns 401. The token has expired, and Billing Service must request a new one.

??? question "3. Spot the mistake: an API decodes the JWT, reads scope orders.read and allows the request. What is missing?"

    The signature and the identity checks. Anyone can forge readable claims; only a verified signature, issuer, audience and expiry make them trustworthy.

??? question "4. Can an opaque token be a bearer token?"

    Yes. Opaque describes the format. Bearer describes how the token is presented.

??? question "5. Why does a valid token with scope orders.read get 403 for DELETE, and not 401?"

    The token passed all identity checks, so the caller is known. Only the permission is missing.

??? question "6. Your API must reject revoked tokens within seconds. Which check fits better?"

    Introspection, or very short token lifetimes. A locally checked JWT stays valid until it expires.

??? question "7. An attacker copies a DPoP-bound token from a log file. Why can he not use it?"

    He also needs a fresh proof signed with the caller's private key. He does not have that key.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level, architect path: [Decide](../03-decide/index.md): which approach fits which situation.
- Next level, hands-on path: [Build](../04-build/index.md): implement these checks in Python.
- Deep dives: [OAuth 2.0](../../../authorization/oauth2/index.md) · [Token validation](../../access-token-validation/index.md) · [Mutual TLS](../../mutual-tls/index.md)
- Lookup: [authentication catalogue](units/authentication-catalogue.md) with older and special methods.

## Sources

Checked 2026-12-12. Standards; examples are not executed.

- [RFC 6749, OAuth 2.0: client authentication and Client Credentials](https://www.rfc-editor.org/rfc/rfc6749#section-4.4)
- [RFC 6750, Bearer token usage](https://www.rfc-editor.org/rfc/rfc6750)
- [RFC 7519, JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519) and [RFC 8725, JWT best current practice](https://www.rfc-editor.org/rfc/rfc8725)
- [RFC 9068, JWT profile for access tokens](https://www.rfc-editor.org/rfc/rfc9068)
- [RFC 7517, JSON Web Key](https://www.rfc-editor.org/rfc/rfc7517)
- [RFC 7662, Token introspection](https://www.rfc-editor.org/rfc/rfc7662)
- [RFC 9449, DPoP](https://www.rfc-editor.org/rfc/rfc9449) and [RFC 8705, Mutual TLS for OAuth](https://www.rfc-editor.org/rfc/rfc8705)
- [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)
