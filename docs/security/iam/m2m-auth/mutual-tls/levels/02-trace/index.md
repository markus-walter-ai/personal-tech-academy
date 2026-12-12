# Mutual TLS: Trace

## What it is

Level 1 showed that both sides prove their identity with certificates. This level traces the details. You follow the TLS 1.3 handshake, see what each side validates and how a certificate becomes a permission. Then you plan a certificate renewal and see how mTLS works together with OAuth.

!!! tip "Key idea"

    Each side validates the other's certificate chain, validity and name, and the server maps the client identity to explicit permissions.

## Overview

```mermaid
flowchart TD
    H[Handshake] --> V[Validate chain,<br/>time, name]
    V --> M[Map identity<br/>to permissions]
    M --> R[Request allowed]
    V -.->|fails| F[Connection fails]
    M -.->|no right| X[403]
    class R ok
    class F,X fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Which stages does a connection pass?* Handshake, validation, identity mapping. Failures stop at different stages.

**Your path through this lesson** (30 minutes, no installation needed)

1. What happens in the handshake? (7 min)
2. What does each side validate? (6 min)
3. How does a certificate become a permission? (5 min)
4. What happens when certificates expire? (6 min)
5. How does mTLS work with OAuth? (6 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** Billing Service (client certificate `billing-service`) calls Order Service (server certificate `orders.example.com`). Both are signed by the company CA.

## Step 1: What happens in the handshake?

!!! tip "Key idea"

    Both sides sign the handshake with their private keys, which proves key ownership without sending the key.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    B->>O: 1. ClientHello + key share
    O-->>B: 2. ServerHello, certificate request
    O-->>B: 3. server certificate, signature, Finished
    B->>O: 4. client certificate, signature, Finished
    B->>O: 5. encrypted GET /orders/42
    O-->>B: 6. 200 if permitted
```

*In which order do the messages flow?* The server proves itself first, then the client; only then does HTTP start.

Each signature covers all handshake messages so far. A replayed or altered handshake therefore fails. The negotiated keys then encrypt the HTTP traffic. This is a simplified full handshake without session resumption.

??? question "Quick check: Why can an attacker not replay a recorded client signature?"

    The signature covers the fresh values of this handshake. A recorded one does not match a new handshake.

## Step 2: What does each side validate?

!!! tip "Key idea"

    A certificate passes only if its chain, validity period, usage and name all fit the receiver's rules.

!!! note "Definition: Trust chain"

    A trust chain links a certificate through intermediate certificates to a CA in the receiver's trust store.

| Check | Fails when |
|---|---|
| chain | an issuer is missing or not trusted |
| validity period | the certificate expired or is not yet valid |
| key usage | the certificate is not meant for client or server use |
| name | the server name or client identity does not match the rules |

*What can make a certificate fail?* Any of the four checks. Revocation checks come on top where the policy requires them.

!!! warning "Never switch off verification"

    "Fixing" an error by disabling certificate checks removes the whole protection. Fix the trust store or the name instead.

??? question "Quick check: What should a caller do when its server certificate check fails?"

    Check the expected name, trust chain, validity and configuration. Do not disable certificate validation.

## Step 3: How does a certificate become a permission?

!!! tip "Key idea"

    The server reads the validated client identity and looks it up in an explicit permission table.

| Client identity | Allowed |
|---|---|
| `billing-service` | `GET /orders/*` |
| `reporting-job` | `GET /reports/*` |
| any other trusted identity | nothing |

*What may each identity do?* Only what the table grants; being trusted is not enough.

The identity comes from a defined certificate field, here the Subject Alternative Name `spiffe://shop/billing-service`. After the handshake, Python's `getpeercert()` returns the verified certificate. The check is then a lookup:

```python title="Python: permission table for certificate identities"
PERMISSIONS = {
    "spiffe://shop/billing-service": {("GET", "/orders/")},
    "spiffe://shop/reporting-job": {("GET", "/reports/")},
}

def authorize(peer_cert, method, path):
    uris = [v for k, v in peer_cert.get("subjectAltName", ()) if k == "URI"]
    if len(uris) != 1:
        return 403
    allowed = PERMISSIONS.get(uris[0], set())
    if any(method == m and path.startswith(p) for m, p in allowed):
        return 200
    return 403
```

For Billing Service this returns 200 for `GET /orders/42`, but 403 for `DELETE /orders/42` and for `GET /reports/7`. If a gateway terminates mTLS, it passes the identity over a protected path. The backend blocks direct calls.

??? question "Quick check: Why is 'any certificate from our CA may call admin endpoints' dangerous?"

    One compromised service, or one wrongly issued certificate, would get full admin access.

## Step 4: What happens when certificates expire?

!!! tip "Key idea"

    Renew well before expiry, check that new connections work, then retire the old certificate.

!!! note "Definition: Revocation"

    Revocation marks a certificate as invalid before its expiry date, for example after its key was stolen.

| Time | Action | Result |
|---|---|---|
| 11:00 | renew Billing's certificate | new connections use the new one |
| 11:05 | verify a test connection | 200 |
| 12:00 | old certificate expires | old certificate no longer accepted |
| key stolen | revoke and remove trust | stolen certificate rejected where revocation is checked |

*What happens over time?* Renewal before expiry avoids outages. Revocation handles compromise.

Existing connections can outlive a renewal or revocation. Plan to close them. A service mesh automates renewal, often with lifetimes of hours.

??? question "Quick check: The certificate expires at 12:00 and nobody renewed it. What happens at 12:01?"

    New connections fail at the handshake. Existing connections may still run until they close.

## Step 5: How does mTLS work with OAuth?

!!! tip "Key idea"

    mTLS can authenticate an OAuth client and bind its token to the certificate, making copies useless.

!!! note "Definition: Certificate-bound token"

    A certificate-bound token carries a fingerprint of the client certificate. The API accepts it only over mTLS with that same certificate.

```json title="Decoded token payload: certificate-bound token"
{"sub": "billing-service", "aud": "order-service", "scope": "orders.read",
 "cnf": {"x5t#S256": "bwcK0esc3ACC3DB2Y5_lESsXE8o9ltc05O89jdN-dg2"}}
```

| Combination | Effect |
|---|---|
| mTLS at the token endpoint | client authenticates without a secret |
| certificate-bound token at the API | a copied token fails without the certificate |

*What does each combination add?* The first replaces the client secret; the second makes the token useless without the key.

Using mTLS at the token endpoint does not bind the token by itself. The server must issue the `cnf` claim, and the API must check it.

??? question "Quick check: How can mTLS and OAuth work together?"

    mTLS authenticates the OAuth client and can bind the access token to its certificate. The API still checks token validity and permission.

## Putting it together

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    B->>O: 1. handshake with client certificate
    Note over O: chain, time, usage, name
    Note over O: identity billing-service: GET allowed
    B->>O: 2. GET /orders/42
    O-->>B: 3. 200
```

*What does a complete mTLS call look like?* The connection is trusted first, then the identity is mapped to a permission.

=== "Generic"

    Use an established TLS library and, for tests, a disposable test CA. Never ship test certificates.

=== "AWS"

    API Gateway HTTP API mTLS uses a Regional custom domain and a trust store in S3. It does not check revocation by itself. Disable the default endpoint, and pass the client identity to the backend safely.

**You can now:**

- trace the TLS 1.3 handshake with client certificates
- name the four certificate checks
- map a client identity to explicit permissions
- plan renewal and explain revocation
- combine mTLS with OAuth

## Check your understanding

??? question "1. What does each signature in the handshake prove?"

    That the sender owns the private key of its certificate, for exactly this handshake.

??? question "2. Trace: Billing's certificate is valid until 12:00. What should the team do, and when?"

    Renew around 11:00, verify that new connections work, then retire the old certificate. Handle existing connections separately.

??? question "3. Spot the mistake: the gateway checks client certificates, but the backend also accepts direct calls."

    Callers can bypass the gateway and its mTLS check. Block direct access to the backend.

??? question "4. Why does a certificate-bound token resist theft?"

    The API requires the same client certificate over mTLS. A thief has the token but not the private key.

??? question "5. Transfer: a service mesh issues certificates valid for 24 hours. What does that change?"

    Renewal must be fully automatic, and a stolen certificate is useful for at most a day.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Related: [Access token validation, Trace](../../../access-token-validation/levels/02-trace/index.md) for sender-constrained tokens.
- Overview: [M2M Authentication, Decide](../../../levels/03-decide/index.md)

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 9846, TLS 1.3](https://www.rfc-editor.org/info/rfc9846/)
- [RFC 5280, X.509 certificates and revocation](https://www.rfc-editor.org/rfc/rfc5280)
- [RFC 8705, Mutual TLS for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8705)
- [SPIFFE concepts](https://spiffe.io/docs/latest/spiffe-about/spiffe-concepts/)
- [API Gateway HTTP API mutual TLS](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-mutual-tls.html)
