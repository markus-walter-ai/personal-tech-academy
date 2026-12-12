# Mutual TLS and certificates

## What it is

Mutual Transport Layer Security (mTLS) authenticates both peers of a protected network connection. Each peer proves that it controls the private key for its certificate. This is useful when backend services must establish identity without sending a reusable password to each other.

## Overview

The client and server each have a key pair and a certificate. A trusted certificate authority signs certificates. Each receiver validates the other peer's certificate and key proof. An application permission rule still decides what the authenticated peer may do.

Start with [Level 1](levels/01-understand/index.md) (10–15 min), then [Level 2](levels/02-trace/index.md) (20–30 min). Basic HTTP is enough to start. Levels 3–5 are not yet available for this topic. To compare with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Small example (fictional)

Billing Service connects to Order Service. Both validate the other peer's certificate and key proof before the API receives the order request. A caller with an untrusted certificate is rejected; a trusted caller still needs read permission.

## Sources

[RFC 9846: TLS 1.3](https://www.rfc-editor.org/info/rfc9846/) (July 2026, supersedes RFC 8446); [RFC 8705: OAuth mTLS and certificate-bound access tokens](https://www.rfc-editor.org/rfc/rfc8705) (2020); [API Gateway HTTP API mutual TLS](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-mutual-tls.html). Consulted 2026-12-09.
