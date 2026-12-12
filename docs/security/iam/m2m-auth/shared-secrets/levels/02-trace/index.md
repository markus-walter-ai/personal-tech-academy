# Shared secrets: Trace

## What it is

Level 1 showed that a receiver checks a key against its registry. This level traces that check in detail. You see what the receiver stores and in which order it checks a request. You also learn how to rotate a key and what to do after a leak. All examples use the same request: Billing Service reads order 42.

!!! tip "Key idea"

    A safe key check stores no secret, checks in a fixed order and lets two keys overlap during rotation.

## Overview

```mermaid
flowchart TD
    R[Request with key] --> L[Look up key ID]
    L --> V[Verify secret]
    V --> P[Check permission]
    P --> A[200]
    L -.->|unknown, disabled| X[401]
    V -.->|wrong| X
    P -.->|missing| F[403]
    class A ok
    class X,F fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*In which order does the receiver check?* Find the record, verify the secret, then check the permission.

**Your path through this lesson** (25 minutes, no installation needed)

1. What does the receiver store? (5 min)
2. How is one request checked? (5 min)
3. How does rotation work? (6 min)
4. What do you do when a key leaks? (5 min)
5. Where do shared secrets reach their limits? (4 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** Billing Service holds the key `billing-k1.EXAMPLE_SECRET_1`.

## Step 1: What does the receiver store?

!!! tip "Key idea"

    The receiver stores a key ID, a verifier and metadata, but never the secret itself.

A good key has two parts: a non-secret key ID and a random secret. The ID finds the record. The secret proves possession.

!!! note "Definition: Verifier"

    A verifier is a value derived from the secret that lets the receiver check it without storing it. **Example:** the SHA-256 hash of a random secret.

```json title="Stored key record (JSON)"
{"key_id": "billing-k1", "verifier": "5f1c…e9", "client": "billing",
 "scopes": ["orders.read"], "active": true, "expires": "2027-06-30"}
```

| Field | Purpose |
|---|---|
| `key_id` | find the record, safe to log |
| `verifier` | check the secret |
| `scopes` | what the key may do |
| `active`, `expires` | turn the key off without deleting it |

*Why each field?* Together they allow checks, rights and controlled retirement.

!!! warning "Random keys and passwords are different"

    A fast hash is fine for long random keys. Human-chosen passwords need a slow password hash such as Argon2 or bcrypt.

??? question "Quick check: Why is the key ID safe to log, but not the secret?"

    The ID alone grants nothing. The secret is what an attacker could reuse.

## Step 2: How is one request checked?

!!! tip "Key idea"

    Each check rejects early or passes on, and the secret comparison takes the same time for every input.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    participant R as Registry
    B->>O: 1. GET /orders/42, key billing-k1.…
    O->>R: 2. look up billing-k1
    R-->>O: 3. record: active, orders.read
    Note over O: compare verifier, check scope
    O-->>B: 4. 200, order 42
```

*Who does what?* Order Service reads the record and does all checks itself.

The comparison uses a constant-time function. A normal string comparison stops at the first wrong character. An attacker could measure that and guess the secret step by step.

| Input | Fails at | Result |
|---|---|---|
| `billing-k1.EXAMPLE_SECRET_1` | nothing | 200 |
| `billing-k9.anything` | look-up | 401 |
| `billing-k1.wrong` | secret | 401 |
| valid key, `DELETE` | permission | 403 |

*Where does each request stop?* Identity problems give 401; only the permission check gives 403.

??? question "Quick check: Why should the 401 for an unknown ID and for a wrong secret look the same to the caller?"

    Different messages would tell an attacker which key IDs exist.

## Step 3: How does rotation work?

!!! tip "Key idea"

    Register the new key first, switch the caller, and disable the old key last.

!!! note "Definition: Rotation"

    Rotation replaces a credential with a new one and retires the old one in a controlled way.

| Time | Registry | Billing Service | Result |
|---|---|---|---|
| 10:00 | k1 active, k2 added | uses k1 | 200 |
| 10:02 | k1 and k2 active | switches to k2 | 200 |
| 10:05 | k1 disabled | uses k2 | 200 |
| 10:06 | k1 disabled | old copy uses k1 | 401 |

*What happens at each moment?* The overlap from 10:00 to 10:05 prevents downtime. After 10:05, only k2 works.

Secret storage and the receiver's registry are two places. Updating the value in the secret manager alone does not change the receiver. Also, a container that read the key at startup keeps the old value until it restarts.

??? question "Quick check: What happens to k1 after it is disabled?"

    The receiver rejects k1, even if a caller still has it.

## Step 4: What do you do when a key leaks?

!!! tip "Key idea"

    Disable a leaked key at once, issue a new one, and trace its use by key ID.

A key can leak through a log file, a repository or a screenshot. There is no overlap in that case.

```mermaid
flowchart TD
    L[Leak found] --> D[Disable key at once]
    D --> N[Issue new key]
    N --> I[Search logs by key ID]
    class L fail
    class D,N ok
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*In which order do you react?* Stop the damage first, restore service second, investigate third.

| Symptom | First check |
|---|---|
| 401 after rotation | caller still uses the old key, registry state, expiry |
| 403 with a valid key | scopes of the key, rules for this object |
| key appears in a log | disable, rotate, check what was accessed |
| one key used by every job | split into one key per caller |

*What do you check first?* The table maps typical symptoms to the first place to look.

??? question "Quick check: A key appears in a public repository. Do you wait for the planned rotation?"

    No. Disable it immediately, then issue a new key and investigate.

## Step 5: Where do shared secrets reach their limits?

!!! tip "Key idea"

    Shared secrets are simple, but every copy works and every receiver must manage every key.

| Situation | Better choice |
|---|---|
| vendor accepts only keys | keep keys, protect and rotate them |
| many callers and many APIs | short-lived OAuth tokens |
| caller runs on a cloud platform | workload identity, no stored secret |
| copies must be useless | mutual TLS |

*When should you move on from keys?* When scale, platform support or the damage of a copy make another approach better.

!!! abstract "Deep dive: compare all approaches"

    [M2M Authentication, Decide](../../../levels/03-decide/index.md) compares shared secrets with tokens, mutual TLS and platform identity.

??? question "Quick check: Why do keys get hard to manage with ten APIs and ten callers?"

    Every API must store and rotate a key for every caller it serves, which can mean up to 100 records.

## Putting it together

```mermaid
sequenceDiagram
    participant Op as Operator
    participant O as Order Service
    participant B as Billing Service
    Op->>O: 1. add k2 (k1 still active)
    Op->>B: 2. deliver k2 via secret manager
    B->>O: 3. GET with k2: 200
    Op->>O: 4. disable k1
```

*How does a safe rotation run?* Add, deliver, switch, disable, always in this order.

**You can now:**

- describe the registry record and why it holds a verifier
- trace a key check and predict 200, 401 or 403
- run a rotation with overlap and react to a leak
- name when another approach fits better

## Check your understanding

??? question "1. Why does the receiver store a verifier instead of the key?"

    A leaked registry then contains no usable keys. The receiver can still check a presented key.

??? question "2. Predict: at 10:03 Billing Service still uses k1. What happens?"

    200. Both keys are active during the overlap until 10:05.

??? question "3. Spot the mistake: if stored == presented: allow()"

    A normal comparison can leak timing, and it suggests the plain key is stored. Store a verifier and compare in constant time.

??? question "4. How can a team rotate a vendor key without exposing it in logs?"

    Register a replacement and distribute it through the secret manager. Switch and verify the caller, retire the old key, and log only the key ID.

??? question "5. Transfer: how would you limit the damage of a key that cannot be rotated quickly?"

    Give it the narrowest scopes, an expiry date, rate limits and monitoring by key ID.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Hands-on: [Build](../04-build/index.md): implement exactly this check and rotation in Python.
- Overview: [M2M Authentication, Decide](../../../levels/03-decide/index.md)

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 7617, The Basic HTTP Authentication Scheme](https://www.rfc-editor.org/rfc/rfc7617)
- [OWASP REST Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [Python hmac.compare_digest](https://docs.python.org/3/library/hmac.html#hmac.compare_digest)
- [AWS Secrets Manager rotation](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
