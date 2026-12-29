# Machine-to-Machine Authentication (M2M Auth)

## What it is

Machine-to-machine authentication lets one program prove to another program who it is, without a person signing in. Backend services, scheduled jobs and deployment pipelines use it whenever they call a protected API. The receiver must know **who** is calling and **what** that caller may do.

M2M Auth gives a service its own identity. It does not forward the identity of a user. If you need both, start with the [IAM identity contexts](../index.md). [Token exchange](../authorization/oauth2/token-exchange.md) shows a case with both: a service proves its own identity and acts for a user.

!!! tip "Key idea"

    A protected service answers only a program that proves who it is and is allowed to do the request.

## Overview

This is an **overview topic**. It explains the problem and helps you choose. Each solution is a **technology topic** of its own, with its own levels.

```mermaid
flowchart TD
    M[M2M Auth:<br/>problem and choice] --> K[Shared secrets]
    M --> T[OAuth and tokens]
    M --> C[Mutual TLS]
    M --> P[Platform identity]
    class M service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*How is the topic organized?* One overview on top, one technology topic per solution below it.

| Technology | Basic idea | Levels |
|---|---|---|
| [Shared secrets](shared-secrets/index.md) | both sides know a secret, for example an API key | 1, 2, 4 |
| [OAuth 2.0](../authorization/oauth2/index.md) and [Token validation](access-token-validation/index.md) | a trusted server issues a short-lived token | 1, 2 · 1, 2, 4, 5 |
| [Mutual TLS](mutual-tls/index.md) | the caller proves it owns a private key | 1, 2 |
| [Workload identity](workload-identity/index.md) | the platform supplies the identity | 1, 2 |

## Your learning path

```mermaid
flowchart TD
    U[M2M: 1 Understand] --> L2[Each technology:<br/>2 Trace]
    L2 --> D[M2M: 3 Decide]
    L2 --> B[Technology:<br/>4 Build, 5 Operate]
    class U,D service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*In which order do you learn?* Overview first, then the technologies, then back to the overview to decide. Build and Operate are optional per technology.

| Step | Read | You can afterwards ... |
|---|---|---|
| 1 | [M2M, Level 1 Understand](levels/01-understand/index.md) (25 min) | explain identity, permission, secret, token and the alternatives |
| 2 | Level 2 Trace of each technology (20 to 30 min each) | trace each mechanism with real data and predict failures |
| 3 | [M2M, Level 3 Decide](levels/03-decide/index.md) (40 min) | compare all approaches, choose one and write an ADR |
| 4 (optional) | Build and Operate of a technology, for example [Token validation, Build](access-token-validation/levels/04-build/index.md) | implement and run it |

## Quick reference

Use this section to look things up after you have read the levels.

**What does each approach check?**

| Approach | Receiver checks | A copy is usable? |
|---|---|---|
| API key | key ID and verifier | yes, until disabled |
| OAuth bearer token | signature, `iss`, `aud`, `exp`, scope | yes, until `exp` |
| Mutual TLS | certificate chain and key proof | no |
| Platform identity | request signature and policy | until credentials expire |

**Which credential goes where?**

| Credential | Sent to | Never sent to |
|---|---|---|
| client secret | authorization server | protected API, logs |
| access token | protected API | logs, URLs |
| private key | nobody | anyone |

**Which status code means what?**

| Code | Meaning | Retry helps? |
|---|---|---|
| 401 | "I don't know who you are" | yes, with a new credential |
| 403 | "I know you, but you may not do this" | no |

**Which approach for which situation?** (details in [Decide](levels/03-decide/index.md))

| Situation | First choice |
|---|---|
| caller runs on a platform with workload identity | platform identity |
| many callers and many internal APIs | OAuth Client Credentials |
| vendor API that accepts only keys | API key, rotated, in a secret manager |
| a copied credential must be useless | mutual TLS or DPoP |

**Further lookup:** shared [operating rules](levels/03-decide/units/operations-across-mechanisms.md) for all approaches, and the [authentication catalogue](catalogue.md) with older and special methods (Basic, Digest, Kerberos, NTLM, SAML, HMAC signatures and more).

## Sources

Checked 2026-12-12. [RFC 6749 OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749), [RFC 6750 Bearer tokens](https://www.rfc-editor.org/rfc/rfc6750), [RFC 9068 JWT access tokens](https://www.rfc-editor.org/rfc/rfc9068), [RFC 8705 mTLS](https://www.rfc-editor.org/rfc/rfc8705), [RFC 9700 OAuth security BCP](https://www.rfc-editor.org/rfc/rfc9700), [AWS ECS task roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html).
