# Shared secrets: API keys and HTTP Basic

## What it is

A shared secret is a value that both the caller and the receiver know. The caller sends it with every request; the receiver checks it against its registry. API keys and HTTP Basic are the common forms. This is a technology topic within [M2M Authentication](../index.md).

!!! tip "Key idea"

    Whoever presents the secret counts as the caller, so the secret must stay secret and each caller needs its own.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How do API keys and HTTP Basic identify a caller? | 15 min |
| [2 Trace](levels/02-trace/index.md) | What exactly is stored and checked, and how does rotation work? | 25 min |
| [4 Build](levels/04-build/index.md) | How do I implement checks and rotation in Python? | 40 min |

*Which levels exist?* Understand and Trace for everyone, Build for the hands-on path. To compare with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Quick reference

| Rule | Why |
|---|---|
| one key per caller | separate identity, rights and revocation |
| store a verifier, not the key | a leaked registry is useless |
| compare in constant time | no timing leaks |
| send keys only in headers over HTTPS | URLs and plain HTTP leak |
| rotate with overlap; disable at once after a leak | no downtime, no lingering access |

| Status | Meaning |
|---|---|
| 401 | key unknown, wrong, disabled or expired |
| 403 | key valid, permission missing |

## Sources

Checked 2026-12-12. [RFC 7617](https://www.rfc-editor.org/rfc/rfc7617), [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html), [OWASP Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).
