# Machine-to-Machine Authentication (M2M Auth)

## What it is

Machine-to-machine authentication is how one software system proves its identity to another, without a person signing in.

It is needed whenever an application calls a protected service: a backend calls another backend, a scheduled job reads data, or a deployment pipeline uses a cloud API. The receiver must know who makes the request and what that caller may do.

Authentication answers **who are you?** Authorization answers **what may you do?**

## Overview

There are several ways to establish machine identity. Start with these families. The names in the last column are examples, not terms to memorize yet.

| Family | Basic idea | Examples |
| --- | --- | --- |
| Shared secret | Both systems know a secret | Password, Basic Auth, API key |
| Token | A trusted authority grants access | OAuth access token, Kerberos ticket |
| Key or certificate | Caller proves it holds a private key | Mutual TLS, signed request |
| Platform identity | The runtime supplies an identity and credentials | AWS IAM role, Kubernetes ServiceAccount |

These families can overlap. A platform can issue a token. An OAuth client can prove identity with a certificate.

**Bearer vs. JWT:** Bearer describes how a token is used (possession is enough). JSON Web Token (JWT) describes a format for structured statements, called claims. An access token can be both. These are not competing authentication systems.

### Your learning path

Start with Level 1 if M2M authentication is new to you. You do not need to understand the full catalogue before you start.

| Read | What you will understand | Suggested time |
| --- | --- | --- |
| [Level 1 — Awareness](levels/01-awareness/index.md) | The landscape and one complete access-token example | 15–25 min |
| [Level 2 — Understanding](levels/02-understanding/index.md) | Token formats, validation, proof of possession and decision criteria | 25–40 min |
| [Level 3 — Implementation](levels/03-implementation/index.md) | Test a protected Python API on your computer | 45–60 min |

For lookup rather than sequential reading: [Authentication catalogue](levels/02-understanding/units/authentication-catalogue.md) (older and modern methods, token types, anti-patterns). Optional [real Keycloak integration](levels/03-implementation/units/keycloak-integration.md).

Level 4 (Production) and Level 5 (Expertise) are planned, not available. No AWS account or Docker is needed for the main reading path or first lab.

## Small example (fictional)

A reporting application needs to read a private status endpoint. A trusted server issues an access token that grants read permission. The reporting application sends the token to the protected endpoint. The receiver checks the token and permits the read request. The same token does not allow the reporting application to change the data. Level 1 explains this flow step by step.

Related topic: [OAuth 2.0](../authorization/oauth2/index.md).

## Sources

[RFC 6749](https://www.rfc-editor.org/rfc/rfc6749#section-4.4), [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750), [AWS ECS task roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html); reviewed 2026-12-09.
