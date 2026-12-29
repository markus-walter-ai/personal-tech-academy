# Access token validation: Trace

## What it is

Level 1 sorted out the terms. This level traces a real validation. You read every claim of a JWT access token and follow the API's checks in order. You also see what happens when keys rotate. Then you compare local checks with introspection and see how key-bound tokens resist copying.

!!! tip "Key idea"

    The API checks the signature first, then issuer, audience, expiry and type, and the scope last.

## Overview

```mermaid
flowchart TD
    T[Token] --> S[Signature]
    S --> C[Claims: iss, aud, exp, typ]
    C --> P[Scope and business rule]
    P --> A[200]
    S -.->|fails| X[401]
    C -.->|fails| X
    P -.->|fails| F[403]
    class A ok
    class X,F fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*In which order does the API check?* Signature, then claims, then permission. Only the last step can give 403.

**Your path through this lesson** (30 minutes, no installation needed)

1. What is inside a JWT access token? (6 min)
2. In which order does the API check it? (7 min)
3. What happens when the issuer rotates keys? (5 min)
4. What if the API cannot read the token? (6 min)
5. What if someone copies the token? (6 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** Billing Service reads order 42 from Order Service with a 5-minute token from `https://auth.example.com`.

## Step 1: What is inside a JWT access token?

!!! tip "Key idea"

    The header says how the token was signed, the payload says who, for whom, until when and with which rights.

!!! note "Definition: Claim"

    A claim is one statement inside a token. **Example:** `"exp": 1800000300` states the expiry time.

Decoded, the example token looks like this:

```json title="Decoded JWT access token: header and payload"
{"alg": "RS256", "kid": "key-1", "typ": "at+jwt"}
{"iss": "https://auth.example.com", "sub": "billing", "aud": "order-service",
 "iat": 1800000000, "exp": 1800000300, "scope": "orders.read", "jti": "a81f"}
```

| Claim | Question it answers |
|---|---|
| `iss` | who issued it? |
| `sub` | who is the caller? |
| `aud` | which API may accept it? |
| `iat`, `exp` | issued and expires when (seconds since 1970)? |
| `scope` | what may the caller do? |
| header `kid`, `typ` | which key signed it, which token type? |

*What does each claim answer?* Together they describe caller, target, lifetime and rights.

??? question "Quick check: Which claim stops a token for inventory-service from working at Order Service?"

    The audience claim, `aud`.

## Step 2: In which order does the API check it?

!!! tip "Key idea"

    Every claim is untrusted until the signature is verified with a key from the issuer's key set.

!!! note "Definition: JSON Web Key Set (JWKS)"

    A JWKS is the list of public keys an issuer publishes. The API picks the key whose ID matches the token's `kid`.

The issuer publishes it at a fixed address, for example `https://auth.example.com/.well-known/jwks.json`:

```json title="JWKS document: the issuer's public keys"
{"keys": [{"kty": "RSA", "kid": "key-1", "use": "sig", "alg": "RS256",
           "n": "u1Xc…(342 characters)…Qw", "e": "AQAB"}]}
```

`n` and `e` are the two numbers of the RSA public key. There is nothing secret in a JWKS.

```mermaid
sequenceDiagram
    participant A as Issuer
    participant B as Billing Service
    participant O as Order Service
    A-->>O: 1. JWKS (loaded once, cached)
    B->>O: 2. GET /orders/42 + token
    Note over O: alg allowed, signature, iss, aud, exp, typ
    Note over O: then scope orders.read
    O-->>B: 3. 200, order 42
```

*Who needs which key?* The issuer signs with its private key; the API verifies with the public key from the JWKS.

The API takes the algorithm list and the key source from its own configuration, never from the token. [JWT signature verification](../../signature-verification.md) explains the check itself and the related RFCs. It also rejects other token types, for example an ID token.

| Request | Fails at | Result |
|---|---|---|
| at `1800000100`, all correct | nothing | 200 |
| at `1800000301` | `exp` | 401 |
| scope `orders.write` only, GET | scope | 403 |

*Which check stops each request?* Identity problems give 401; a missing right gives 403.

??? question "Quick check: Why must the API not take the key URL from the token header?"

    An attacker could point it to his own key and sign any token he likes.

## Step 3: What happens when the issuer rotates keys?

!!! tip "Key idea"

    The issuer publishes a new key before signing with it, so the API knows every valid key.

| Phase | JWKS contains | Tokens signed with |
|---|---|---|
| announce | key-1, key-2 | key-1 |
| switch | key-1, key-2 | key-2 |
| retire (after max token lifetime) | key-2 | key-2 |

*Why does the switch break nothing?* The API already has key-2, and old tokens still verify with key-1.

The API refreshes its cached JWKS on a schedule, and once more when it sees an unknown `kid`. It limits these refreshes, so fake `kid` values cannot flood the issuer.

!!! warning "Rotation is not revocation"

    Rotating keys does not invalidate tokens already issued with the old key while it stays published.

??? question "Quick check: The issuer signs with key-2 before publishing it. What happens?"

    The API does not know key-2 and rejects every new token until it fetches the new JWKS.

## Step 4: What if the API cannot read the token?

!!! tip "Key idea"

    For an opaque token, the API must ask the issuer whether the token is still active.

!!! note "Definition: Token introspection"

    Introspection is a call in which the API asks the issuer about a token. The answer says if it is active and what it allows.

```http title="HTTP request: token introspection"
POST /introspect HTTP/1.1
Host: auth.example.com
Authorization: Basic b3JkZXJzOkVYQU1QTEVfU0VDUkVU
Content-Type: application/x-www-form-urlencoded

token=EXAMPLE_OPAQUE_TOKEN
```

The answer could be `{"active": true, "scope": "orders.read", "aud": "order-service"}`. Order Service authenticates itself for this call.

| | Local JWT check | Introspection |
|---|---|---|
| extra call per request | no | yes, or a short cache |
| issuer down | works with cached keys | requests fail |
| revoked token | valid until `exp` | rejected at once |

*What do you trade?* Speed and independence against fast revocation.

??? question "Quick check: Compare both checks during an issuer outage."

    Local validation continues with cached keys until tokens expire. Fresh introspection fails, so the API must reject requests.

## Step 5: What if someone copies the token?

!!! tip "Key idea"

    A sender-constrained token also needs proof of the caller's private key, so a copy alone is useless.

!!! note "Definition: Sender-constrained token"

    A sender-constrained token is bound to a key of the caller. The API accepts it only with proof that the caller holds this key.

```mermaid
flowchart TD
    T[Copied token] --> X{Key proof?}
    X -->|bearer: not needed| Y[Accepted]
    X -->|bound: missing| N[Rejected]
    class Y fail
    class N ok
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Why is a copied bound token useless?* The thief has the token, but not the private key.

With DPoP, the caller sends a fresh proof with every request. Decoded, a real proof looks like this:

```json title="Decoded DPoP proof: header and payload"
{"typ": "dpop+jwt", "alg": "ES256",
 "jwk": {"kty": "EC", "crv": "P-256", "x": "nyPifQoh…", "y": "n-tqXhGH…"}}
{"htm": "GET", "htu": "https://orders.example.com/orders/42",
 "iat": 1800000000, "jti": "e1j3V_bKic8"}
```

The proof is signed with the caller's private key and names method, URL and time. The access token contains `"cnf": {"jkt": "<thumbprint of that jwk>"}`, so the API can check that both belong together.

| Binding | Proof | Defined in |
|---|---|---|
| mutual TLS | client certificate in the handshake | RFC 8705 |
| DPoP | a signed proof per request (`DPoP` header) | RFC 9449 |

*Which bindings exist?* Both add key proof on top of HTTPS; neither replaces it.

!!! abstract "Deep dive: certificates"

    [Mutual TLS, Trace](../../../mutual-tls/levels/02-trace/index.md) explains the handshake behind certificate binding.

??? question "Quick check: Does DPoP change the token format?"

    No. The token can still be a JWT. DPoP adds a separate proof that the caller holds the bound key.

## Putting it together

```mermaid
sequenceDiagram
    participant A as Issuer
    participant B as Billing Service
    participant O as Order Service
    A-->>O: 1. JWKS with key-1, key-2
    B->>O: 2. GET + JWT signed with key-2
    Note over O: key by kid, signature, claims, scope
    O-->>B: 3. 200, 401 or 403
```

*What does a complete validation look like?* The API picks the key by `kid`, verifies, checks claims and scope, then answers.

**You can now:**

- read every claim of a JWT access token
- list the checks in order and predict 200, 401 or 403
- explain key rotation from the API's view
- compare local checks with introspection
- explain why sender-constrained tokens resist copying

## Check your understanding

??? question "1. What should happen to a validly signed token intended for inventory-service?"

    Order Service rejects it with 401, because the audience is wrong.

??? question "2. Trace three requests: valid token at 1800000100, the same token at 1800000301, a valid token with only orders.write for a GET."

    The first succeeds if all checks pass. The second is expired (401). The third lacks read permission (403).

??? question "3. Spot the mistake: the API decodes the JWT, reads scope orders.read and allows the request."

    It never verified the signature or the identity claims. Anyone can forge readable claims.

??? question "4. Your API must reject revoked tokens within seconds. Which check fits better?"

    Introspection, or very short token lifetimes. A locally checked JWT stays valid until it expires.

??? question "5. Transfer: why should the API limit JWKS refreshes for unknown kid values?"

    Otherwise an attacker can send tokens with random `kid` values and make the API flood the issuer.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Hands-on: [Build](../04-build/index.md) implements these checks in Python; [Operate](../05-operate/index.md) covers rotation, outages and diagnosis.
- Related: [OAuth 2.0, Trace](../../../../authorization/oauth2/levels/02-trace/index.md) explains how the token is issued.
- Overview: [M2M Authentication, Decide](../../../levels/03-decide/index.md)

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 7519, JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519) and [RFC 8725, JWT best current practice](https://www.rfc-editor.org/rfc/rfc8725)
- [RFC 9068, JWT profile for access tokens](https://www.rfc-editor.org/rfc/rfc9068)
- [RFC 7517, JSON Web Key](https://www.rfc-editor.org/rfc/rfc7517)
- [RFC 7662, Token introspection](https://www.rfc-editor.org/rfc/rfc7662)
- [RFC 8705, Mutual TLS for OAuth](https://www.rfc-editor.org/rfc/rfc8705) and [RFC 9449, DPoP](https://www.rfc-editor.org/rfc/rfc9449)
- [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)
