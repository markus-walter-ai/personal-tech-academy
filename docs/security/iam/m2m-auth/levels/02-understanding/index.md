# Machine-to-Machine Authentication — Understanding

## What it is

Token validation means checking whether a credential is trustworthy, still valid and intended for the receiving system. In Level 1, an application obtained an access token and used it to call a protected API. Now we ask how the API decides whether to trust the token, how token types differ, and when a different method is useful.

You can read this page without opening the catalogue. Basic HTTP and the idea of an access token are enough to start.

## Overview

There are four different questions about a token. Do not mix their answers.

| Question | Meaning | Example |
| --- | --- | --- |
| Purpose | What does the credential allow? | Access token for an API |
| Format | How is its data represented? | JWT or opaque |
| Presentation | What does the caller present? | Bearer token or token bound to a key |
| Issuance | How does the caller get it? | OAuth Client Credentials |

A JSON Web Token (JWT) is a format. A bearer token is a presentation method: the caller presents the token itself. OAuth is a framework that defines how to obtain and use access tokens. These concepts can be combined.

One further question is whose identity the token represents. An app-only Client Credentials token is not automatically a user token. If Billing needs the user and the calling service, use an appropriate delegated token or independently verified service and user context. A token's client_id may identify the OAuth client that obtained it; it does not prove which process presents a bearer token. See the [IAM identity contexts](../../../index.md) and [OAuth Token Exchange](../../../authorization/oauth2/levels/02-understanding/index.md).

**Reading path:** 25–40 min. Learn token validation first, then stronger proof and alternative methods. Use the [authentication catalogue](units/authentication-catalogue.md) for all historical methods and detailed comparisons.

## Worked example: one access token

This is the same fictional example as Level 1. Billing Service is the caller. Order Service is the protected API. An authorization server grants Billing Service read access to order 42 for five minutes. It must not grant deletion.

!!! note "Definition: Claim"

    A claim is a statement in a token, such as the issuer, intended recipient or expiry time.

!!! note "Definition: JWT and opaque token"

    A JSON Web Token (JWT) represents claims in a structured format. A signed JWT enables integrity and origin checks. An opaque token is a value whose meaning cannot be read directly by the API.

## How the API validates a token

### Signed JWT: local validation

A signed JWT can contain the following illustrative claims. This is decoded data, not a real token.

```json
{
  "iss": "https://issuer.example.invalid",
  "sub": "billing-service",
  "aud": "order-service",
  "iat": 1800000000,
  "exp": 1800000300,
  "scope": "orders.read"
}
```

| Claim | Question |
| --- | --- |
| iss (issuer) | Who issued it? |
| sub (subject) | Which identity is represented? |
| aud (audience) | Which API is it for? |
| iat / exp | When was it issued and when does it expire? |
| scope | What operations are granted? |

The API checks the signature using a trusted verification key. It checks issuer, audience, expiry and the expected token profile. Only then does it check scope. Reading the token is not the same as validating it. A token profile specifies the claims and rules for a particular token type.

!!! note "Definition: JWKS"

    A JSON Web Key Set (JWKS) is a set of keys. An API can retrieve trusted public signing keys from its configured issuer. The issuer keeps its private signing key secret.

```mermaid
sequenceDiagram
    participant A as Authorization Server
    participant B as Billing Service
    participant O as Order Service
    A-->>B: Signed token
    A-->>O: Trusted public keys (retrieved separately)
    B->>O: GET /orders/42 with token
    O->>O: Verify signature, claims and scope
    O-->>B: 200, order 42
```

*The API uses the public key to verify; it does not need the issuer's private key.* In this example, the token expires at 1,800,000,300 seconds since the Unix epoch. At 1,800,000,100, it can be accepted if all checks pass. At 1,800,000,301, it is expired. A token for inventory-service fails the audience check even before expiry.

### Opaque token: ask a trusted server

!!! note "Definition: Token introspection"

    Introspection lets a protected API ask an authorization server about the status and properties of an access token.

The opaque token contains no claims the API can read directly. Order Service sends it to a configured introspection endpoint using its own authentication. The server may respond with active=true and scope=orders.read. Order Service checks that the token is for this resource and permits the request.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    participant A as Authorization Server
    B->>O: GET /orders/42 with opaque token
    O->>A: Authenticated token introspection
    A-->>O: Active, audience, scope
    O->>O: Check target and permission
    O-->>B: 200, order 42
```

*The API obtains token information from the trusted server.* An inactive token is rejected. Signed JWTs can also be introspected.

| Local JWT validation | Introspection |
| --- | --- |
| Usually no remote check per request | Remote check or controlled cache |
| Cached keys can work during an issuer outage | Fresh checks may fail during an outage |
| A revoked token may remain valid until expiry | Revocation can be reflected in the response; caching delays changes |

### Optional AWS mapping

Cognito issues an access token. API Gateway HTTP API JWT authorizer checks signature, issuer, audience (or client_id if aud is absent), time claims and configured route scope. The route requires orders/read. It forwards a permitted GET to Order Service. Prevent bypass and keep business authorization in the application. API Gateway JWT authorizers are not general opaque-token introspection endpoints.

```mermaid
flowchart TD
    C[Cognito] -->|Token| B[Billing Service]
    B -->|GET with token| G[API Gateway]
    G -->|Verified GET| O[Order Service]
```

*The gateway performs token checks before the application receives the request.*

## What if a token is stolen?

!!! note "Definition: Bearer token"

    A valid bearer token can be presented by whoever possesses it. The API does not require a separate key proof.

!!! note "Definition: Proof of possession"

    The caller proves that it controls a key. With a sender-constrained token, the API also checks the connection between that key and the token.

If someone copies a bearer token, they may use it while it remains valid. A sender-constrained token alone is insufficient. The caller also needs the corresponding key proof.

Two examples are mutual TLS certificate-bound tokens and DPoP (Demonstrating Proof of Possession). DPoP uses a signed proof associated with the HTTP request. The API checks the token binding, method, URI, time and replay conditions. The detailed catalogue explains more.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization Server
    participant O as Order Service
    B->>A: Token request and key proof
    A-->>B: Token bound to key
    B->>O: Token and request proof
    O->>O: Verify token, key binding and proof
    O-->>B: 200 if authorized
```

*The token alone cannot satisfy the key proof.* This is a conceptual DPoP-style sequence. It does not replace HTTPS.

## How do I choose an approach?

Start with what the receiving system supports. Then consider credential lifetime, permission granularity, trust boundary and operating effort.

| Situation | Approach to evaluate |
| --- | --- |
| Standard protected backend API | OAuth Client Credentials |
| Services with a certificate infrastructure | Mutual TLS, possibly combined with OAuth |
| Legacy Windows domain service | Kerberos service tickets |
| ECS workload calling IAM-protected AWS API | ECS task role and SigV4 request signing |
| CI job calling cloud API | Federated workload identity rather than a stored permanent key |
| Older vendor system that only accepts an API key | Narrowly scoped key, protected and rotated; plan migration if possible |

For AWS IAM, temporary credentials comprise an access key ID, secret access key and session token. The client uses them to sign its API request. This is not an OAuth bearer token. AWS checks the signature and IAM permission. The API must support AWS authorization.

```mermaid
flowchart TD
    R[ECS task role] -->|Temporary credentials| B[Billing Service]
    B -->|Signed GET| G[API Gateway IAM]
    G -->|Permitted GET| O[Order Service]
```

*The same fictional GET succeeds with a different trust mechanism.*

## Common mistakes

Do not trust a JWT just because its claims are readable. Do not accept a token for the wrong API. Do not use an employee's permanent password or personal token for scheduled machine work. Do not disable certificate checks or place bearer tokens in URLs and logs.

Read the [authentication catalogue](units/authentication-catalogue.md) for detailed token purposes, protocol history (Basic, Digest, NTLM, Kerberos, OAuth 1.0, SAML and others), signing methods and specific anti-patterns.

## Check your understanding

1. Can an opaque token be a bearer token?
2. Why does a token for inventory-service fail at order-service?
3. What is the difference between a local JWT check and introspection?
4. Why is a copied DPoP-bound token alone insufficient?
5. Which method fits a legacy Windows domain service? Which fits an ECS task using IAM?

??? question "Show the answers"

    1. Yes. Opaque describes format; bearer describes presentation.
    2. Its audience does not match the receiving API.
    3. Local validation uses trusted signing keys and claims. Introspection asks a trusted server about token state and properties.
    4. The caller also needs the bound key proof. The API must check binding and replay conditions.
    5. Kerberos is a domain-oriented option. ECS task role credentials with SigV4 fit the IAM-protected API.

## Choose a deeper chapter

The [technology map](../../index.md) links the five essential subjects to their own Levels 1 and 2. For this chapter, the comparison and validation flow are sufficient; the individual deep dives are optional. The historical catalogue is not a mandatory reading list.

## Next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Then [implement the validation checks](../03-implementation/index.md).

## Sources

Additional protocol references: [SASL RFC 4422](https://www.rfc-editor.org/rfc/rfc4422), [SCRAM RFC 5802](https://www.rfc-editor.org/rfc/rfc5802), [SSH authentication RFC 4252](https://www.rfc-editor.org/rfc/rfc4252), [SAML OAuth profile RFC 7522](https://www.rfc-editor.org/rfc/rfc7522), [S3 presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html), [Azure SAS](https://learn.microsoft.com/en-us/azure/storage/common/storage-sas-overview).

Standards and vendor documentation consulted 2026-12-09; examples are conceptual.

- [OAuth 2.0 RFC 6749](https://www.rfc-editor.org/rfc/rfc6749), [Bearer RFC 6750](https://www.rfc-editor.org/rfc/rfc6750), [Security BCP RFC 9700](https://www.rfc-editor.org/rfc/rfc9700).
- [JWT RFC 7519](https://www.rfc-editor.org/rfc/rfc7519), [JWT BCP RFC 8725](https://www.rfc-editor.org/rfc/rfc8725), [JWT access token RFC 9068](https://www.rfc-editor.org/rfc/rfc9068).
- [Introspection RFC 7662](https://www.rfc-editor.org/rfc/rfc7662), [Revocation RFC 7009](https://www.rfc-editor.org/rfc/rfc7009), [JWT client assertion RFC 7523](https://www.rfc-editor.org/rfc/rfc7523), [Token exchange RFC 8693](https://www.rfc-editor.org/rfc/rfc8693), [Device grant RFC 8628](https://www.rfc-editor.org/rfc/rfc8628).
- [mTLS RFC 8705](https://www.rfc-editor.org/rfc/rfc8705), [DPoP RFC 9449](https://www.rfc-editor.org/rfc/rfc9449), [HTTP Message Signatures RFC 9421](https://www.rfc-editor.org/rfc/rfc9421).
- [Basic RFC 7617](https://www.rfc-editor.org/rfc/rfc7617), [Digest RFC 7616](https://www.rfc-editor.org/rfc/rfc7616), [Kerberos RFC 4120](https://www.rfc-editor.org/rfc/rfc4120), [OAuth 1.0 RFC 5849](https://www.rfc-editor.org/rfc/rfc5849), [Cookies RFC 6265](https://www.rfc-editor.org/rfc/rfc6265), [NTLM overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/ntlm-overview), [SAML Core 2.0](https://docs.oasis-open.org/security/saml/v2.0/saml-core-2.0-os.pdf).
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html), [GitHub PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).
- [Kubernetes service accounts](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/), [SPIFFE concepts](https://spiffe.io/docs/latest/spiffe-about/spiffe-concepts/).
- [Cognito resource servers](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html), [API Gateway JWT](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html), [API Gateway IAM](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html), [ECS task roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html), [AWS temporary credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html).

