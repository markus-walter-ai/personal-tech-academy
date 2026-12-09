# Mutual TLS and certificates — Awareness

## What it is

Mutual Transport Layer Security (mTLS) authenticates both peers of a protected network connection. Each peer proves that it controls the private key for its certificate. This is useful when backend services must establish identity without sending a reusable password to each other.

## Overview

The client and server each have a key pair and a certificate. A trusted certificate authority signs certificates. Each receiver validates the other peer's certificate and key proof. An application permission rule still decides what the authenticated peer may do.

**Goal:** Explain the difference between ordinary HTTPS and mTLS and identify certificate, key and permission. **Time:** 10–15 min. Basic HTTP; no installation.

## Worked example: both services prove their identities

This is a fictional example. Billing Service needs to read order 42. Order Service accepts connections only from trusted clients. Each service has a private key and a certificate.

!!! note "Definition: Key pair and certificate"

    A key pair contains a private key and a corresponding public key. A certificate binds a public key to a named identity. A certificate authority (CA) signs certificates. The private key remains secret.

With ordinary certificate-based HTTPS, Billing checks that it is talking to the expected Order Service. With mTLS, Order Service also checks Billing's certificate and proof that Billing controls its private key.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    B->>O: Start TLS connection
    O-->>B: Certificate request, server certificate and key proof
    B->>O: Client certificate and key proof
    B->>O: GET /orders/42 over established connection
    O-->>B: 200 if read permission allows
```

*This is a simplified full handshake with client certificates.* Both parties must validate their peer before trusting the connection. Private keys are not transmitted.

If Billing has a trusted certificate and the read permission, Order Service returns order 42. An unknown certificate can cause connection establishment to fail, before the HTTP request is processed. A different trusted service may establish a connection but receive 403 because it lacks read permission.

### Optional AWS mapping

Amazon API Gateway can require client certificates on a Regional HTTP API custom domain. The gateway checks certificates against a configured trust store. The backend still needs permission checks and a trusted way to identify the calling service. Disable alternative entry paths that would bypass client-certificate enforcement.

## Limits

mTLS protects and authenticates a connection. It does not automatically grant read or write permissions. A stolen private key can be misused. Certificate renewal and trust-store updates require an operational process.

## Check your understanding

Does mTLS automatically authorize every API operation?

??? question "Show the answer"

    No. It authenticates the peers; the receiver still enforces the operation's permissions.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Continue to [Level 2](../02-understanding/index.md).

## Sources

[RFC 9846: TLS 1.3](https://www.rfc-editor.org/info/rfc9846/) (July 2026, supersedes RFC 8446); [RFC 8705: OAuth mTLS and certificate-bound access tokens](https://www.rfc-editor.org/rfc/rfc8705) (2020); [API Gateway HTTP API mutual TLS](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-mutual-tls.html). Consulted 2026-12-09. Examples are conceptual, not deployed.
