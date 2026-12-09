# Shared secrets: API keys and HTTP Basic

## What it is

A shared secret is a credential known to a caller and checked by a receiver. It is the simplest way to identify a backend caller when no separate token issuer exists.

## Overview

The caller holds a secret. The receiver has a trusted record for that secret and a permission rule. HTTP Basic sends a name and password; an API key commonly sends a single random value. Neither proves possession of a separate private key.

Start with [Level 1](levels/01-awareness/index.md) (10–15 min), then [Level 2](levels/02-understanding/index.md) (20–30 min). Basic HTTP is enough to start. Levels 3–5 are not yet available for this topic. Return to the [M2M technology map](../index.md) for alternatives.

## Small example (fictional)

Billing Service sends its assigned key to Order Service. The receiver finds the key's registration and read permission, and returns order 42. A caller with no valid key is rejected. If a valid key lacks read permission, the request is still denied.

## Sources

[RFC 7617: Basic HTTP Authentication](https://www.rfc-editor.org/rfc/rfc7617) (2015); [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html); [AWS API Gateway usage plans](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html); [ECS secret storage](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html). Consulted 2026-12-09.
