# Mutual TLS: Understand

## What it is

With normal HTTPS, only the server proves who it is. With mutual TLS (mTLS), the client proves its identity too, with a certificate and a private key. No password or token travels over the network. Backend services use it when they must trust each other, often inside a service mesh.

!!! tip "Key idea"

    In mutual TLS both sides prove they own a private key, so a copied certificate alone is useless.

## Overview

```mermaid
flowchart LR
    CA[Certificate authority] -.->|signs| B[Client]
    CA -.->|signs| O[Server]
    B <-->|both prove identity| O
    class CA authority
    class B caller
    class O service
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Who takes part?* A certificate authority vouches for both sides, and both sides prove their identity to each other.

**Your path through this lesson** (15 minutes, no installation needed)

1. How does normal HTTPS prove identity? (4 min)
2. What does mutual TLS add? (3 min)
3. Who vouches for a certificate? (4 min)
4. Does a certificate grant permissions? (4 min)

You need only general knowledge of HTTPS. **Example used in this lesson:** Billing Service reads order 42 from Order Service. Each service has its own certificate.

## Step 1: How does normal HTTPS prove identity?

!!! tip "Key idea"

    The server shows a certificate and proves it owns the matching private key; the client checks both.

!!! note "Definition: Key pair"

    A key pair is a private key, kept secret, and a public key, shared openly. What the private key signs, the public key can verify.

!!! note "Definition: Certificate"

    A certificate is a signed document that binds a public key to a name. **Example:** "this public key belongs to orders.example.com".

This is what Billing Service's certificate contains, shortened from `openssl x509 -text`:

```text title="Certificate fields of Billing Service (openssl x509 -text, shortened)"
Issuer:      CN = Shop Internal CA
Subject:     O = Shop, CN = billing-service
Not Before:  Dec 12 2026    Not After: Jan 11 2027
Public Key:  RSA 2048 bit
Subject Alternative Name:  URI:spiffe://shop/billing-service
Extended Key Usage:        TLS Web Client Authentication
Signature:   sha256WithRSAEncryption (by Shop Internal CA)
```

| Field | Means |
|---|---|
| Issuer | who signed it (the CA) |
| Subject, Alternative Name | whose identity it is |
| Not Before, Not After | when it is valid |
| Extended Key Usage | what it may be used for (here: client) |

*What does a certificate say?* Who it belongs to, who vouches for it, when it is valid and what it may be used for. In normal HTTPS only the server shows one.

??? question "Quick check: Is the private key sent during the handshake?"

    No. The owner only signs with it. The other side verifies the signature with the public key.

## Step 2: What does mutual TLS add?

!!! tip "Key idea"

    Mutual TLS adds the reverse check: the server also asks for the client's certificate and key proof.

!!! note "Definition: Mutual TLS (mTLS)"

    Mutual TLS is TLS in which both client and server present certificates and prove they own the private keys.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    B->>O: 1. start TLS
    O-->>B: 2. server certificate + proof, "send yours"
    B->>O: 3. client certificate + proof
    B->>O: 4. GET /orders/42 (encrypted)
    O-->>B: 5. 200
```

*What happens before the first HTTP request?* Both sides show certificates and prove key ownership.

??? question "Quick check: What is the difference between ordinary HTTPS and mTLS?"

    In both, the client checks the server. With mTLS, the server also requests and verifies the client's certificate and key proof.

## Step 3: Who vouches for a certificate?

!!! tip "Key idea"

    A certificate is trusted only if it is signed by a certificate authority that the checking side trusts.

!!! note "Definition: Certificate authority (CA)"

    A certificate authority signs certificates after it checks who asks. **Example:** a company-internal CA, or a service mesh CA.

| Certificate signed by | Order Service trusts it? |
|---|---|
| the company CA in its trust store | yes |
| an unknown CA | no, the connection fails |
| nobody (self-signed, not in trust store) | no |

*Which certificates are accepted?* Only those that lead back to a trusted CA.

??? question "Quick check: An attacker creates his own certificate named billing-service. Does Order Service accept it?"

    No. It is not signed by a CA that Order Service trusts.

## Step 4: Does a certificate grant permissions?

!!! tip "Key idea"

    A certificate proves who is calling; the server must still decide what that caller may do.

| Caller | Result |
|---|---|
| Billing Service, trusted certificate, read allowed | 200, order 42 |
| unknown certificate | TLS fails, no HTTP request at all |
| Reporting Job, trusted certificate, no read right | connection works, 403 |

*Where does each caller stop?* Unknown certificates stop at the connection. Known callers without rights stop at the permission check.

!!! warning "Trusted does not mean allowed"

    If every certificate from the company CA may call every endpoint, one compromised service can do everything.

=== "Generic"

    The receiver maps the certificate identity, for example `billing-service`, to explicit permissions.

=== "AWS"

    API Gateway can require client certificates on a Regional custom domain with a trust store in S3. The backend still checks permissions, and the default endpoint must be disabled so nobody bypasses mTLS.

??? question "Quick check: Does mTLS automatically authorize every API operation?"

    No. It authenticates the peers. The receiver still enforces permissions for each operation.

## Putting it together

```mermaid
flowchart TD
    C[Client certificate] --> T{Signed by trusted CA?}
    T -->|no| F[Connection fails]
    T -->|yes| P{Permission?}
    P -->|no| X[403]
    P -->|yes| OK[200]
    class F,X fail
    class OK ok
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*What does the server decide?* First trust at the connection, then permission in the application.

**You can now:**

- explain certificate, key pair and certificate authority
- tell normal HTTPS from mutual TLS
- predict where a request with an unknown or unauthorized certificate stops

## Check your understanding

??? question "1. Why is a copied client certificate useless to an attacker?"

    The certificate is public. Without the private key, the attacker cannot produce the key proof.

??? question "2. Classify three callers: Billing with a trusted certificate and read right, a caller with an unknown CA, Reporting with a trusted certificate but no read right."

    Billing gets 200. The unknown CA fails at the TLS handshake. Reporting connects but gets 403.

??? question "3. Spot the mistake: 'All services share one client certificate and key.'"

    The server cannot tell the services apart, and one leak exposes all. Each service needs its own key and certificate.

??? question "4. What does the certificate authority do?"

    It checks who asks and signs their certificate. Receivers trust certificates signed by CAs in their trust store.

??? question "5. Transfer: why do service meshes like mTLS?"

    The mesh issues and rotates certificates automatically, so every service gets an identity without stored passwords.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Trace](../02-trace/index.md): the handshake, validation, identity mapping, expiry and OAuth.
- Overview: [M2M Authentication](../../index.md) compares mTLS with the other approaches.

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 9846, TLS 1.3](https://www.rfc-editor.org/info/rfc9846/)
- [RFC 5280, X.509 certificates](https://www.rfc-editor.org/rfc/rfc5280)
- [RFC 8705, Mutual TLS for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8705)
- [API Gateway HTTP API mutual TLS](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-mutual-tls.html)
