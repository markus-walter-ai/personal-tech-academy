# Identity and Access Management (IAM)

## What it is

Identity and Access Management (IAM) covers how systems identify people and applications, and decide what each may do.

Authentication answers **who are you?** Authorization answers **what may you do?** In a distributed system, a service can act for itself or on behalf of a user. These are different security decisions.

## Overview: whose identity matters?

| Context | Whose access? | Typical credentials or mechanisms |
| --- | --- | --- |
| User access | A person requests an operation | User access token, Personal Access Token (PAT), session |
| Machine access | A service acts in its own name | OAuth Client Credentials, service account, certificate, workload identity |
| Delegated access | A service acts on behalf of a user or another subject | Token Exchange, On-Behalf-Of, user token with separate service authentication |

These contexts can coexist. A user can start an operation that causes several services to communicate. The receiving service may need to know both the user and the calling service.

**Reading path:** Understand the three contexts first (about 5–10 minutes). Then read [Machine-to-Machine Authentication](m2m-auth/index.md) for machine credentials and [OAuth 2.0](authorization/oauth2/index.md) for authorization and token issuance. The [authorization topic](authorization/index.md) covers access decisions.

!!! note "Definition: Subject and actor"

    The subject is the identity that a security statement is about. The actor is the party acting on that subject's behalf in a delegation model. The immediate network caller is a separate fact that may require its own authentication.

## Worked example: reading an invoice

The following three cases are fictional. Alice is a customer. Customer Backend is the application that receives her request. Billing Service stores invoice 42. A trusted authorization server can issue access tokens. Alice is allowed to read invoice 42, but not another customer's invoice.

### A. A user accesses an API

```mermaid
flowchart TD
    U[Alice using an app] -->|User access token| B[Billing Service]
    B -->|Invoice 42 if permitted| U
```

*The token represents access granted in the user's context.* Billing validates the token and checks ownership of the invoice. OAuth Authorization Code with PKCE is commonly used for obtaining user access. Proof Key for Code Exchange (PKCE) protects authorization-code exchange. OpenID Connect (OIDC) adds a standard user identity layer. Its ID token is for the client, not a substitute for an API access token.

### B. A machine acts for itself

```mermaid
flowchart TD
    A[Authorization Server] -->|Service access token| C[Scheduled Billing Job]
    C -->|Read request with service token| B[Billing Service]
```

*No user token is required.* The job authenticates with its own registered machine identity and obtains a service token through OAuth Client Credentials. A service account is one form of technical identity; a permanent user account and password are not required. The job must have its own authorized scope. An app-only token does not automatically carry the identity of a user who happened to trigger the job.

### C. A service acts for a user

Customer Backend receives Alice's request and calls Billing Service. Billing may need to verify that Customer Backend is allowed to call it and that Alice is allowed to read this invoice.

```mermaid
flowchart TD
    U[Alice using an app] -->|User access token| C[Customer Backend]
    C -->|User context and service proof| B[Billing Service]
    B --> P{Required permissions satisfied?}
    P -->|Yes| R[Return invoice 42]
    P -->|No| D[Reject request]
```

*Both identities can matter. The arrow shows logical context, not a requirement to send two tokens.*

| Design | What reaches Billing | Trust boundary |
| --- | --- | --- |
| User-token forwarding | Existing user access token | Only if valid for Billing and forwarding is allowed; bearer possession alone does not identify the immediate service |
| User token + mTLS | User access token and authenticated TLS peer | Billing can check user access and the service certificate independently |
| Token Exchange | New, target-specific access token | Issuer validates the input token and service authorization; delegated token may identify subject and actor |
| App-only downstream call | Service credential only | The upstream trusted backend must enforce user permissions; Billing has no automatic user identity |

mTLS is mutual Transport Layer Security. The receiving peer checks the caller's certificate and key proof during connection setup. Token Exchange is a protocol for obtaining a new token from an existing credential under issuer policy. Read the [OAuth delegation deep dive](authorization/oauth2/levels/02-understanding/index.md) for the concrete exchange and its limits.

## Where do PAT, OAuth, Bearer and JWT fit?

| Term | What it describes |
| --- | --- |
| Personal Access Token (PAT) | Usually a credential bound to a user account, even when used by a script |
| OAuth Authorization Code | A grant commonly used for user-authorized access |
| OAuth Client Credentials | A grant for the confidential client's own or prearranged access |
| OAuth Token Exchange | A grant to obtain a different token under explicit policy |
| OpenID Connect | Identity layer for user authentication |
| Bearer | Possession of a valid token is sufficient to present it |
| JSON Web Token (JWT) | A format for structured token claims |

Do not confuse a token's format, grant, presentation method and represented identity. An OAuth access token can be a JWT or an opaque value. A PAT can be a bearer credential without being a machine identity.

### Optional real-world mapping: GitHub

| Credential | Identity and permission boundary |
| --- | --- |
| User's PAT | User's own access, limited by token permissions |
| GitHub App installation access token | Installed application, limited by installation permissions and repository access |
| GitHub App user access token | Application acting for the user; both app and user permissions constrain access |

For long-lived independent automation, evaluate an installed application rather than a personal token. This is a conceptual comparison, not a change to any GitHub account or credential.

## Why the distinction matters

A service with broad permissions might read invoice 99 for Alice even though Alice may only read invoice 42. This is a confused deputy problem: a privileged component is induced to misuse its authority for another party. Do not trust an arbitrary user-ID header or simply replace a user token with a more privileged service token. Enforce the user's object-level permission at the chosen trusted boundary. If the receiver must authorize both identities, provide verifiable context and apply both policies.

### Check your understanding

A user token is issued for Customer Backend. Can it be sent unchanged to Billing Service, which expects a different audience? Does a Client Credentials token identify Alice?

??? question "Show the answers"

    No, not if Billing is outside the token's intended audience. Obtain a token for the correct target under an authorized flow. A Client Credentials token normally represents application access, not Alice's identity. Use delegated access or separate verified user context when the receiver needs both identities.

## Sources

Consulted 2026-12-09; conceptual examples, not deployed.

- [RFC 6749: OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749), sections 1.3 and 4.
- [RFC 8693: OAuth Token Exchange](https://www.rfc-editor.org/rfc/rfc8693), sections 1.1 and 4.1.
- [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html).
- [RFC 7636: PKCE](https://www.rfc-editor.org/rfc/rfc7636).
- [GitHub PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) and [GitHub App permissions](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/choosing-permissions-for-a-github-app).
