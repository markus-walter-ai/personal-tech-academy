# Shared secrets: API keys and HTTP Basic — Understanding

## What it is

A shared secret is a credential known to a caller and checked by a receiver. It is the simplest way to identify a backend caller when no separate token issuer exists.

## Overview

The caller holds a secret. The receiver has a trusted record for that secret and a permission rule. HTTP Basic sends a name and password; an API key commonly sends a single random value. Neither proves possession of a separate private key.

**Goal:** Trace lookup, permission checks, credential storage, rotation and the failure of a copied key. **Time:** 20–30 min. Level 1 is recommended. No installation; conceptual examples only.

## Worked example: protect and rotate a read-only key

This example uses fictional services. Billing Service calls Order Service. A credential registry maps a nonsecret identifier, billing-k1, to a verifier, read permission, expiry and enabled state. The actual random secret is never printed. A verifier is a stored value used to check a presented credential.

!!! note "Definition: Rotation"

    Rotation replaces a credential with a new one and retires the old credential in a controlled manner.

A possible key format is an identifier followed by a random secret. The identifier selects the registry row; it does not prove identity. The receiver checks the secret against the stored verifier. A high-entropy secret can be checked using a suitably designed hash or keyed verifier. Human passwords require an appropriate password hashing function. Avoid designing a custom credential protocol.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    participant R as Credential registry
    B->>O: GET /orders/42 with key
    O->>R: Look up key ID and verify secret
    R-->>O: Active, read permission
    O->>O: Check operation and order permission
    O-->>B: 200, order 42
```

*Identity and permission are separate checks.* An active key that lacks read permission is denied (403 in this example).

## What happens during rotation?

| Stage | Registry | Caller |
| --- | --- | --- |
| Before | k1 active | Uses k1 |
| Overlap | k1 and k2 active | Receives and switches to k2 |
| After verification | k1 disabled, k2 active | Uses k2 |

Suppose the caller changes to k2 at 10:02. It succeeds. At 10:05 the operator disables k1. A request using k1 then fails. If k1 is known to be compromised, disable it promptly; do not extend overlap simply for convenience.

The receiver stores credential metadata and verifier securely. The caller must protect the original secret. Never put it in code, URLs, or logs. Use a constant-time comparison where appropriate, rate-limit failures, and use an established security library. Log a nonsecret key identifier and failure class, not the value.

### Optional AWS mapping

Billing Service runs on ECS. Its task role can read only the named secret in AWS Secrets Manager. The software development kit (SDK) retrieves the value. The Order Service or vendor still owns the key registry and rotation contract.

```mermaid
flowchart TD
    S[Secrets Manager] -->|Current key| B[Billing Service on ECS]
    B -->|HTTPS GET with key| O[Order Service]
    O -->|200 if key and permission valid| B
```

*Secret storage is separate from authentication.* Rotating the stored value alone does not update a remote vendor registry. The operator must coordinate both sides. A secret injected into an ECS environment variable at startup does not automatically update in an existing task.

## Compare and diagnose

HTTP Basic sends a name and password each time; a random API key can be scoped to a machine integration. Neither requires a separate token issuer. Both rely on protecting copyable credentials. Use the vendor-supported method where necessary. For independent backend APIs, evaluate short-lived OAuth tokens or workload identity instead.

| Symptom | First check |
| --- | --- |
| 401 after rotation | Caller still uses old key, registry state, expiry |
| 403 with valid key | Read permission and object access rule |
| Secret appears in log | Disable or rotate; investigate affected systems |
| One key used by every job | Split identity and reduce permissions |

Do not fix a 401 by logging the secret or turning off validation. Use the expected key identifier and version in diagnostic records.

## Check your understanding

What happens to k1 after it is disabled?

??? question "Show the answer"

    The receiver rejects k1, even if the caller still has it.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Return to the [M2M technology map](../../../index.md). No independent implementation lab is claimed for this topic.

## Sources

[RFC 7617: Basic HTTP Authentication](https://www.rfc-editor.org/rfc/rfc7617) (2015); [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html); [AWS API Gateway usage plans](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html); [ECS secret storage](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html). Consulted 2026-12-09. Examples are conceptual, not deployed.
