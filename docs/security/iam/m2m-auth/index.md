# Machine-to-Machine Authentication (M2M Auth)

## What it is

Machine-to-machine authentication lets one program prove to another program who it is, without a person signing in. Backend services, scheduled jobs and deployment pipelines use it whenever they call a protected API. The receiver must know **who** is calling and **what** that caller may do.

M2M Auth gives a service its own identity. It does not forward the identity of a user. If you need both, start with the [IAM identity contexts](../index.md).

!!! tip "Key idea"

    A protected service answers only a program that proves who it is and is allowed to do the request.

## Overview

This page is your map. It shows the parts of the topic, the five levels, the deep dives and a quick reference for lookup.

```mermaid
flowchart LR
    C[Caller] -->|proof| S[Protected service]
    S --> A[1. Authentication:<br/>who?]
    A --> Z[2. Authorization:<br/>allowed?]
    P[Proof types] -.-> C
```

*What does every approach have in common?* The caller sends a proof. The service checks identity first, then permission.

The proof comes in four families. Each has its own deep dive:

| Family | Basic idea | Deep dive |
|---|---|---|
| Shared secret | Both sides know a secret, for example an API key | [Shared secrets](shared-secrets/index.md) |
| Token | A trusted server issues a short-lived pass | [OAuth 2.0](../authorization/oauth2/index.md) · [Token validation](access-token-validation/index.md) |
| Certificate | The caller proves it owns a private key | [Mutual TLS](mutual-tls/index.md) |
| Platform identity | The cloud or cluster supplies the identity | [Workload identity](workload-identity/index.md) |

## Your learning path

The five levels build on each other. After Level 2 the path splits: **Decide** is the architect path, **Build** and **Operate** are the hands-on path.

```mermaid
flowchart LR
    L1[1 Understand] --> L2[2 Trace]
    L2 --> L3[3 Decide]
    L2 --> L4[4 Build] --> L5[5 Operate]
```

*Which level comes after which?* Decide needs only Trace. Operate needs Build.

| Level | Guiding question | You can afterwards ... | Time |
|---|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How does it work in principle? | explain identity, permission, secret, token and the alternatives | 25 min |
| [2 Trace](levels/02-trace/index.md) | What exactly happens, also when it fails? | trace a token from request to validation and predict each failure | 35 min |
| [3 Decide](levels/03-decide/index.md) | Which approach fits which situation? | choose an approach with criteria and write a short ADR | 35 min |
| [4 Build](levels/04-build/index.md) | How do I implement it? | write an API key check, a JWT check and a protected HTTP API | 60 min |
| [5 Operate](levels/05-operate/index.md) | How do I keep it running? | rotate credentials, diagnose 401 waves and monitor the right signals | 40 min |

**How the levels and deep dives fit together:** a level explains how the parts work *together*. A deep dive explains *one* technology in detail. Each explanation lives in one place only, so the levels link to the deep dives instead of repeating them.

## Quick reference

Use this section to look things up after you have read the levels.

**Which credential goes where?**

| Credential | Sent to | Never sent to |
|---|---|---|
| Client secret | Authorization server | Protected API, logs |
| Access token | Protected API | Logs, URLs |
| Private key | Nobody (stays with its owner) | Anyone |

**Which status code means what?**

| Code | Meaning | Typical cause | Retry helps? |
|---|---|---|---|
| 401 Unauthorized | "I don't know who you are" | missing, expired or invalid token | yes, with a new token |
| 403 Forbidden | "I know you, but you may not do this" | scope or permission missing | no |

**What must an API check in a JWT access token?** In this order: allowed algorithm and signature, issuer (`iss`), audience (`aud`), expiry (`exp`), token type, then scope, then the business rule.

**Which approach for which situation?** (details in [Level 3](levels/03-decide/index.md))

| Situation | First choice |
|---|---|
| Caller runs on a platform with workload identity | Platform identity, no stored secret |
| Many callers and many internal APIs | OAuth 2.0 Client Credentials with short-lived tokens |
| Vendor API that accepts only keys | API key, narrow scope, rotated, stored in a secret manager |
| A copied credential must be useless | Mutual TLS or sender-constrained tokens |

**Further lookup:** the [authentication catalogue](levels/02-trace/units/authentication-catalogue.md) lists older and special methods (Basic, Digest, Kerberos, NTLM, SAML, HMAC signatures and more) for recognition.

## Sources

Checked 2026-12-12. [RFC 6749 OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749), [RFC 6750 Bearer tokens](https://www.rfc-editor.org/rfc/rfc6750), [RFC 9068 JWT access tokens](https://www.rfc-editor.org/rfc/rfc9068), [RFC 8705 mTLS](https://www.rfc-editor.org/rfc/rfc8705), [RFC 9700 OAuth security BCP](https://www.rfc-editor.org/rfc/rfc9700), [AWS ECS task roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html).
