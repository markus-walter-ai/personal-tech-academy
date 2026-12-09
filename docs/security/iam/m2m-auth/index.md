# Machine-to-Machine Authentication (M2M Auth)

## What it is

Machine-to-machine authentication is how one software system proves its identity to another, without requiring a person to sign in. A user may still initiate the business operation. M2M establishes the service's own identity; it does not by itself forward or preserve the user's identity. Start with the [IAM identity-context overview](../index.md) if you need to distinguish user, machine and delegated access.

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
| [Level 1 — Awareness](levels/01-awareness/index.md) | The landscape and one complete access-token example | 20–30 min |
| [Level 2 — Understanding](levels/02-understanding/index.md) | Token formats, validation, proof of possession and decision criteria | 25–40 min |
| [Level 3 — Implementation](levels/03-implementation/index.md) | Test a protected Python API on your computer | 45–60 min |

For lookup rather than sequential reading: [Authentication catalogue](levels/02-understanding/units/authentication-catalogue.md) (older and modern methods, token types, anti-patterns). Optional [real Keycloak integration](levels/03-implementation/units/keycloak-integration.md).

Level 4 (Production) and Level 5 (Expertise) are planned, not available. No AWS account or Docker is needed for the main reading path or first lab.

## Technology map: what to learn in depth

Start with the five essential learning chapters below. They were selected for backend and cloud learning: direct secrets establish the baseline, OAuth and tokens explain protected APIs, certificates explain key proof, and workload identity explains modern credential sourcing. The choice is a learning priority, not a universal ranking of security.

| Essential chapter | What you will learn | Available depth |
| --- | --- | --- |
| [Shared secrets: API keys and Basic Auth](shared-secrets/index.md) | Direct credentials, server checks, storage and rotation | Levels 1–2 |
| [OAuth 2.0](../authorization/oauth2/index.md) | Client authentication, token endpoint, scopes and access-token lifecycle | Levels 1–2 |
| [Access token validation: JWT and opaque tokens](access-token-validation/index.md) | Token format, keys, verification, introspection and revocation | Levels 1–2 |
| [Mutual TLS and certificates](mutual-tls/index.md) | Trust chains, handshake, key proof, certificate lifecycle | Levels 1–2 |
| [Workload identity and federation](workload-identity/index.md) | Platform-managed temporary credentials, AWS IAM/STS and Kubernetes identity | Levels 1–2 |

For the first implementation, use the existing [M2M Level 3 Python lab](levels/03-implementation/index.md). These five chapters teach the mechanisms in detail; independent runnable labs for each are not yet available.

### Compare the same requirement

Suppose Billing Service must read order 42 but must not delete it. The following options assume HTTPS and explicit read permission. The token format is a separate design choice.

| Approach | What Billing presents | Who checks it | Main trade-off |
| --- | --- | --- | --- |
| Direct API key | Registered key | Order Service | Simple integration; key distribution and rotation |
| OAuth Client Credentials | Access token from an issuer | Order Service or its trusted gateway | Central issuance and limited lifetime; issuer and token-validation complexity |
| Mutual TLS | Certificate and private-key proof | TLS receiver | Strong peer identity; certificate and trust lifecycle |
| Platform-issued identity | Temporary credential, e.g. AWS signing credentials | Compatible target | Less permanent secret distribution; depends on runtime and trust policy |

A signed JWT can be the OAuth access token. A platform-issued credential can obtain one. mTLS can complement OAuth. Do not select one item from every row as if they were exclusive alternatives.

### Recognition and specialist topics

| Area | Methods and terms | Depth in this course |
| --- | --- | --- |
| Legacy and enterprise | Digest, Kerberos, NTLM, SAML, OAuth 1.0, SASL/SCRAM, SSH | [Catalogue](levels/02-understanding/units/authentication-catalogue.md), recognition |
| Token types | ID token, refresh token, client assertion, device code, authorization code | [Catalogue](levels/02-understanding/units/authentication-catalogue.md), recognition; OAuth and token chapters cover the essential distinctions |
| Additional key proof | DPoP, HMAC, HTTP Message Signatures, private_key_jwt | Catalogue; DPoP mechanism and private_key_jwt comparison in essential chapters |
| Other runtime and provider identities | SPIFFE/SPIRE, CI OIDC, presigned URLs | Catalogue; workload chapter covers federation, ECS and Kubernetes |

Do not assume these names form mutually exclusive alternatives. The map combines credential formats, transport mechanisms, protocols and sources of credentials. The [token chapter](access-token-validation/index.md) explains the dimensions separately. No obligation to study every historical method.

## Small example (fictional)

A reporting application needs to read a private status endpoint. A trusted server issues an access token that grants read permission. The reporting application sends the token to the protected endpoint. The receiver checks the token and permits the read request. The same token does not allow the reporting application to change the data. Level 1 explains this flow step by step.

Related topic: [OAuth 2.0](../authorization/oauth2/index.md).

## Sources

[RFC 6749](https://www.rfc-editor.org/rfc/rfc6749#section-4.4), [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750), [AWS ECS task roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html); reviewed 2026-12-09.
