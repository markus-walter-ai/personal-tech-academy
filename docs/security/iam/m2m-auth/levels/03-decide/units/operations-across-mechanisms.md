# Operations across mechanisms

## What it is

API keys, tokens, certificates and platform identity fail in different ways. But a few operating rules apply to all of them. This unit collects these shared rules in one place. The technology pages explain the details for each mechanism.

!!! tip "Key idea"

    Every credential expires, rotates and can leak, so every mechanism needs overlap, clear errors, safe logs and alerts.

## Overview

| Rule | In one sentence |
|---|---|
| Overlap | the new credential works before the old one stops |
| Clear errors | 401 for unknown callers, 403 for missing rights |
| Fail closed | if a check cannot finish, reject |
| Safe logs | log the identity of a credential, never the credential |
| Expiry alerts | warn days before anything expires |
| Diagnosis order | callers, reason, claim, recent change |

*Which rules apply to every mechanism?* These six, whatever the caller presents.

## Rule 1: Rotate with overlap

The same three phases work for every credential:

| Credential | Announce | Switch | Retire |
|---|---|---|---|
| API key | add key 2 | caller uses key 2 | disable key 1 |
| token signing key | publish in JWKS | sign with new key | remove after max token lifetime |
| client certificate | trust new certificate | caller presents it | remove old one |

*What do all rotations share?* The new credential is accepted before anyone uses it. After a leak, skip the overlap and revoke at once.

Details: [Shared secrets, Build](../../../shared-secrets/levels/04-build/index.md) · [Token validation, Operate](../../../access-token-validation/levels/05-operate/index.md) · [Mutual TLS, Level 2](../../../mutual-tls/levels/02-trace/index.md)

## Rule 2: Clear errors

| Status | Meaning | Caller should |
|---|---|---|
| 401 | "I do not know who you are" | get a new credential, then retry |
| 403 | "I know you, but you may not do this" | not retry; ask for the right permission |

*What does each status tell the caller?* Whether a new credential helps or not.

## Rule 3: Fail closed

When the receiver cannot complete a check, it rejects the request. Examples: the issuer does not answer an introspection call, the certificate revocation list cannot be loaded, the key registry is down. Allowing the request "to keep things running" turns any outage into an open door.

## Rule 4: Safe logs

| Log this | Never log this |
|---|---|
| key ID, client ID, certificate fingerprint | API key, client secret, private key |
| token `kid`, `jti`, `sub`, failure reason | full token, Authorization header |

*What may appear in a log?* Values that identify a credential, never values that are a credential.

## Rule 5: Expiry alerts

Alert well before anything expires: client secrets, API keys with an end date, certificates, signing keys. A good threshold is 14 days, with a second alert at 3 days. Also alert on a rising 401 rate per caller and reason.

## Rule 6: Diagnosis order

```mermaid
flowchart TD
    A[Auth errors rise] --> B{All callers?}
    B -->|yes| C[Receiver side:<br/>keys, config, deploy]
    B -->|one| D[Caller side:<br/>credential, clock]
    class A fail
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Where do you look first?* At who is affected. All callers point to the receiver; one caller points to that caller. Then read the logged reason and compare with the last change.

## Check your understanding

??? question "1. Which rotation rule holds for API keys, signing keys and certificates alike?"

    Announce, switch, retire: the new credential is accepted before it is used, and the old one is removed last.

??? question "2. The certificate revocation list cannot be loaded. Should the service accept the client certificate?"

    No. It must fail closed and reject, or the outage becomes a security hole.

??? question "3. Spot the mistake: a log line contains Authorization: Bearer eyJ..."

    The full token is logged, so anyone with log access can reuse it. Log `kid`, `jti` and the reason instead.

[Back to M2M Authentication, Decide](../index.md)
