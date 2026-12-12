# Shared secrets: API keys and HTTP Basic

## What it is

A shared secret is a credential known to a caller and checked by a receiver. It is the simplest way to identify a backend caller when no separate token issuer exists.

## Overview

The caller holds a secret. The receiver has a trusted record for that secret and a permission rule. HTTP Basic sends a name and password; an API key commonly sends a single random value. Neither proves possession of a separate private key.

Start with [Level 1 Understand](levels/01-understand/index.md) (10–15 min), then [Level 2 Trace](levels/02-trace/index.md) (20–30 min). Basic HTTP is enough to start. Hands-on: [Level 4 Build](levels/04-build/index.md) checks and rotates keys in Python (40 min). To compare API keys with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Small example (fictional)

Billing Service sends its assigned key to Order Service. The receiver finds the key's registration and read permission, and returns order 42. A caller with no valid key is rejected. If a valid key lacks read permission, the request is still denied.

## Sources

[RFC 7617: Basic HTTP Authentication](https://www.rfc-editor.org/rfc/rfc7617) (2015); [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html); [AWS API Gateway usage plans](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html); [ECS secret storage](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html). Consulted 2026-12-09.
