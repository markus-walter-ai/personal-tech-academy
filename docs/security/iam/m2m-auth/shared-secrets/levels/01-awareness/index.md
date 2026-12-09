# Shared secrets: API keys and HTTP Basic — Awareness

## What it is

A shared secret is a credential known to a caller and checked by a receiver. It is the simplest way to identify a backend caller when no separate token issuer exists.

## Overview

The caller holds a secret. The receiver has a trusted record for that secret and a permission rule. HTTP Basic sends a name and password; an API key commonly sends a single random value. Neither proves possession of a separate private key.

**Goal:** Distinguish a registered API key from HTTP Basic and explain why HTTPS and separate permissions are necessary. **Time:** 10–15 min. Basic HTTP; no installation.

## Worked example: an individual API key

This is fictional. Billing Service needs to read order 42. Order Service holds a registry that maps the caller's key to read permission. An unknown caller has no key.

!!! note "Definition: API key"

    An API key is a provider-defined credential for an API. It can identify a registered client. It is not necessarily an OAuth token.

```http
GET /orders/42 HTTP/1.1
Host: orders.example.invalid
X-API-Key: EXAMPLE_KEY
```

The key shown is a placeholder. Order Service finds the key's registration and checks its permission. Billing gets order 42; an unknown key receives 401 in this design. A valid key without read permission receives 403.

```mermaid
flowchart TD
    B[Billing Service] -->|GET with registered key| O[Order Service]
    O -->|Check key and read permission| R[Credential registry]
    R -->|Read allowed| O
    O -->|200 order 42| B
```

*The receiver checks a local registration.* No separate token issuer is needed.

## How does HTTP Basic differ?

!!! note "Definition: HTTP Basic"

    HTTP Basic uses an Authorization header containing a Base64-encoded user name and password.

For example, the fictional pair demo:pass becomes ZGVtbzpwYXNz. Base64 represents bytes as text; it is not encryption.

```http
Authorization: Basic ZGVtbzpwYXNz
```

The server decodes the pair and verifies the password. Use HTTPS (HTTP over Transport Layer Security) in both approaches. A copied secret can be used until disabled or expired. Give each service a separate credential, and check its permission for each operation.

### Optional AWS mapping

An application on Amazon Elastic Container Service (ECS) can retrieve a vendor API key from AWS Secrets Manager, a service that stores secrets. The receiving vendor still validates the key. AWS API Gateway usage-plan keys are for usage tracking and throttling; AWS advises against using them as the sole access-control mechanism. A supported authorizer or IAM is needed instead.

## Limits

A direct key is simple for a small integration. It becomes difficult to manage when many receivers share the same secret. A secret store reduces accidental exposure, not the ability to reuse a leaked credential.

## Check your understanding

Does Base64 protect a Basic password?

??? question "Show the answer"

    No; Base64 is reversible encoding. HTTPS protects the connection.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Continue to [Level 2](../02-understanding/index.md).

## Sources

[RFC 7617: Basic HTTP Authentication](https://www.rfc-editor.org/rfc/rfc7617) (2015); [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html); [AWS API Gateway usage plans](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html); [ECS secret storage](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html). Consulted 2026-12-09. Examples are conceptual, not deployed.
