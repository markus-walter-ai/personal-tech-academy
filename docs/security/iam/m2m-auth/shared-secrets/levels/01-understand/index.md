# Shared secrets: Understand

## What it is

A shared secret is a value that both the caller and the receiver know. The caller sends it with each request, and the receiver checks it. API keys and HTTP Basic are the two common forms. They are the simplest way for one program to identify itself to another, and many vendor APIs still require them.

!!! tip "Key idea"

    Whoever presents the secret counts as the caller, so the secret must stay secret and each caller needs its own.

## Overview

```mermaid
flowchart LR
    B[Caller] -->|request + secret| O[Receiver]
    O -->|look up| R[Registry]
    class B caller
    class O service
    class R infra
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*Who takes part?* The caller sends the secret, the receiver checks it against its registry of known callers.

- **Caller:** holds the secret and sends it with every request.
- **Receiver:** checks the secret and the caller's permission.
- **Registry:** the receiver's list of known secrets and their rights.

**Your path through this lesson** (15 minutes, no installation needed)

1. How does an API key identify a caller? (4 min)
2. How does HTTP Basic differ? (3 min)
3. Why does every caller need its own key? (4 min)
4. Where should the secret live? (4 min)

You need only general knowledge of HTTP. **Example used in this lesson:** in a fictional online shop, Billing Service reads order 42 from Order Service.

## Step 1: How does an API key identify a caller?

!!! tip "Key idea"

    The receiver looks up the presented key and returns data only if the key is known and allows the request.

!!! note "Definition: API key"

    An API key is a long random string that a provider gives to one calling program. It identifies that program.

```http title="HTTP request: API call with an API key"
GET /orders/42 HTTP/1.1
Host: orders.example.com
X-API-Key: EXAMPLE_KEY_BILLING
```

| Request | Result |
|---|---|
| known key with read permission | 200, order 42 |
| unknown or missing key | 401 |
| known key without read permission | 403 |

*What does the receiver decide?* 401 means unknown caller; 403 means known caller without the right.

??? question "Quick check: Billing Service sends a valid key that only allows writes. What does a GET return?"

    403. The caller is known, but it may not read.

## Step 2: How does HTTP Basic differ?

!!! tip "Key idea"

    HTTP Basic sends a name and a password in a standard header, encoded but not encrypted.

!!! note "Definition: HTTP Basic"

    HTTP Basic is a standard HTTP scheme. The header carries `name:password`, encoded with Base64.

The pair `demo:pass` becomes `ZGVtbzpwYXNz`:

```http title="HTTP header: Basic authentication"
Authorization: Basic ZGVtbzpwYXNz
```

| | API key | HTTP Basic |
|---|---|---|
| what is sent | one random value | name and password |
| header | provider-defined, for example `X-API-Key` | standard `Authorization` |
| typical use | vendor and partner APIs | older services, internal tools |

*How do the two forms differ?* Mainly in format. Both send a reusable secret with every request.

!!! warning "Base64 is not encryption"

    Anyone can decode `ZGVtbzpwYXNz` back to `demo:pass`. Only HTTPS protects the secret on the way.

??? question "Quick check: Does Base64 protect a Basic password?"

    No. Base64 is reversible encoding. HTTPS protects the connection.

## Step 3: Why does every caller need its own key?

!!! tip "Key idea"

    Separate keys give separate identity, separate rights and separate revocation.

Imagine Billing Service and Reporting Job share one key. Then Order Service cannot tell them apart. If the key leaks, you must break both callers to stop the attacker.

| | One shared key | One key per caller |
|---|---|---|
| who called? | unknown | clear from the key |
| different rights | impossible | per key |
| after a leak | all callers break | only one key is replaced |

*What does a separate key buy you?* Clear logs, least privilege and a small blast radius.

??? question "Quick check: Two jobs share one key, and one job is retired. What is the problem?"

    You cannot disable the retired job's access without also stopping the other job.

## Step 4: Where should the secret live?

!!! tip "Key idea"

    Keep secrets out of code and logs, in a secret manager that only the calling program may read.

!!! note "Definition: Secret manager"

    A secret manager is a service that stores secrets encrypted and gives them only to allowed programs. **Example:** AWS Secrets Manager, HashiCorp Vault.

| Place | Verdict |
|---|---|
| source code or repository | never: anyone with read access has the key |
| URL query string | never: URLs end up in logs |
| plain config file on a server | risky: easy to copy |
| secret manager, read at startup | good |

*Where may a secret live?* Only where few programs can read it and nothing writes it to logs.

=== "Generic"

    The calling program reads the key from the secret manager at startup and keeps it in memory.

=== "AWS"

    On Amazon ECS, the task role may read exactly one secret in AWS Secrets Manager:

    ```python
    import boto3
    key = boto3.client("secretsmanager").get_secret_value(
        SecretId="billing/order-service-key")["SecretString"]
    ```

    Note: API Gateway usage-plan keys track usage; AWS advises against using them as the only access control.

??? question "Quick check: Does a secret manager stop a leaked key from working?"

    No. It reduces the chance of a leak. A leaked key works until the receiver disables it.

## Putting it together

```mermaid
sequenceDiagram
    participant S as Secret manager
    participant B as Billing Service
    participant O as Order Service
    S-->>B: 1. key (at startup)
    B->>O: 2. GET /orders/42 + key (HTTPS)
    Note over O: key known? read allowed?
    O-->>B: 3. 200, 401 or 403
```

*What happens from storage to answer?* The key comes from the secret manager, travels over HTTPS and is checked by the receiver.

**You can now:**

- explain how an API key and HTTP Basic identify a caller
- predict 200, 401 or 403 for a request with a key
- explain why every caller needs its own key
- say where a secret may and may not live

## Check your understanding

??? question "1. What is the difference between 401 and 403 for an API key?"

    401: the key is unknown or missing. 403: the key is known but lacks the permission.

??? question "2. Spot the mistake: GET https://orders.example.com/orders/42?api_key=EXAMPLE_KEY"

    The key is in the URL. URLs are written to logs and histories, so the key leaks. Send it in a header.

??? question "3. Why does HTTP Basic need HTTPS?"

    Base64 is only encoding. Without HTTPS, anyone on the network path can read the password.

??? question "4. Why give each caller a different key?"

    Separate identity, permissions and revocation. One compromised key then affects only one caller.

??? question "5. Transfer: a vendor API accepts only a key. Your job runs on ECS. Where do you keep the key?"

    In AWS Secrets Manager, readable only by the job's task role. Never in code or the image.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Trace](../02-trace/index.md): key storage, the check step by step, rotation and leaks.
- Hands-on: [Build](../04-build/index.md): check and rotate keys in Python.
- Overview: [M2M Authentication](../../index.md) compares shared secrets with the other approaches.

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 7617, The Basic HTTP Authentication Scheme](https://www.rfc-editor.org/rfc/rfc7617)
- [OWASP REST Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [AWS API Gateway usage plans](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html)
- [Amazon ECS: pass sensitive data to a container](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html)
