# Mutual TLS and certificates — Understanding

## What it is

Mutual Transport Layer Security (mTLS) authenticates both peers of a protected network connection. Each peer proves that it controls the private key for its certificate. This is useful when backend services must establish identity without sending a reusable password to each other.

## Overview

The client and server each have a key pair and a certificate. A trusted certificate authority signs certificates. Each receiver validates the other peer's certificate and key proof. An application permission rule still decides what the authenticated peer may do.

**Goal:** Trace the TLS handshake, certificate-chain and service-identity checks, renewal and failure diagnosis. **Time:** 20–30 min. Level 1 is recommended. No installation; conceptual examples only.

## Worked example: establish trust before sending HTTP

This is a fictional full TLS 1.3 handshake, without session resumption. Billing Service is the client and Order Service is the server. An organization runs a certificate authority (CA). Its root public certificate is installed as a trust anchor where appropriate.

!!! note "Definition: Trust chain"

    A certificate chain connects a peer certificate to a configured trusted certificate authority. A trust store is the set of locally trusted anchors and related certificates used during verification.

For the example, the server certificate represents orders.example.invalid. Billing Service holds a distinct client certificate representing billing-service. The receiver maps the validated client identity to read permission. Names are illustrative; the application must specify a real identity format and validation rule.

## How does the handshake work?

The initial messages negotiate TLS parameters and exchange public key-agreement values. In a certificate-based full handshake, the server sends its certificate and signs the handshake transcript to prove key control. It requests a client certificate. The client verifies the server, sends its certificate and proves control of its private key. Both sides verify the handshake completion messages and establish protected traffic.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    B->>O: ClientHello and key share
    O-->>B: ServerHello and key share
    O-->>B: Certificate request
    O-->>B: Server certificate, signature, Finished
    B->>B: Validate server chain and identity
    B->>O: Client certificate, signature, Finished
    O->>O: Validate client chain and identity
    B->>O: Encrypted GET order 42
    O-->>B: 200 if permitted
```

*The private key proves identity; negotiated traffic keys protect application data.* This diagram omits protocol details such as encrypted handshake records and extensions.

Certificate validation checks the chain, allowed usage, validity time and applicable revocation policy. Server identity must match the expected service name. Client identity must match the receiver's explicit identity rules. A certificate from a trusted CA is not enough if any subject from that CA can obtain administrative access.

## What happens when certificates expire?

Assume the billing certificate is valid until 12:00. Renew at 11:00, verify that new connections work, and retire the old key and certificate. Rotate trust anchors with a controlled overlap if necessary. If a key is compromised, follow the revocation and trust-removal procedure. Existing connections may need separate handling; renewal alone does not close them.

## Compare with OAuth

OAuth grants access using an access token; mTLS authenticates the connection. They may be combined. OAuth can use mTLS to authenticate a client at the token endpoint. A certificate-bound access token can additionally require the matching client certificate at the protected resource. Merely using mTLS at the token endpoint does not bind the token automatically.

### Optional AWS mapping

API Gateway HTTP API mTLS uses a Regional custom domain with a supported TLS security configuration and a trust store in S3. Billing connects with its client certificate. The gateway validates its chain before forwarding to Order Service.

```mermaid
flowchart TD
    B[Billing Service with client certificate] -->|mTLS connection| G[API Gateway custom domain]
    T[S3 trust store] -->|Trusted certificates| G
    G -->|Forward trusted request| O[Order Service]
    O -->|Order permission check| R[Return or deny]
```

*The gateway is the TLS termination point.* Protect the backend and disable the default endpoint if it would bypass mTLS. API Gateway does not check client certificate revocation automatically. The application or an appropriate additional authorization layer must address revocation and caller permission. A separate TLS connection to the backend does not automatically carry the original peer identity.

## Good and bad practices

| Symptom or design | What to check or change |
| --- | --- |
| Unknown CA | Correct trust anchor and intermediate chain; never disable verification |
| Server name mismatch | Expected host name and certificate identity |
| Expired certificate | Renewal schedule, time and active certificate |
| Trusted client cannot read | Application mapping and read policy |
| All clients share one private key | Separate identity and key per service |
| Certificate checked at gateway only | Protect trusted forwarding and block bypass |

For implementation, use established TLS libraries and a disposable test CA. A runnable certificate-issuance lab is not included in this level. No cloud resource is provisioned.

## Check your understanding

What should a caller do when its server certificate check fails?

??? question "Show the answer"

    Check the expected identity, trust chain, validity and configuration; do not disable certificate validation.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Return to the [M2M technology map](../../../index.md). No independent implementation lab is claimed for this topic.

## Sources

[RFC 9846: TLS 1.3](https://www.rfc-editor.org/info/rfc9846/) (July 2026, supersedes RFC 8446); [RFC 8705: OAuth mTLS and certificate-bound access tokens](https://www.rfc-editor.org/rfc/rfc8705) (2020); [API Gateway HTTP API mutual TLS](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-mutual-tls.html). Consulted 2026-12-09. Examples are conceptual, not deployed.
