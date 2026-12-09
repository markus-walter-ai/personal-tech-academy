# Machine-to-Machine Authentication — Understanding

Billing Service calls GET /orders/42. Its request contains an access token. The token can be a JWT and a bearer token at the same time. These names answer different questions.

**Time:** 45–60 min. Read sections 1–3 first, then 4–7. **Prior knowledge:** basic HTTP and [Level 1](../01-awareness/index.md). No cloud account is required.

**Goals:** classify credentials along independent dimensions; trace issuance and validation; compare historical and modern methods; explain failures and migration choices.

## 1. Four independent questions

!!! note "Definition: Token"

    A token is data that represents a grant, identity statement, session or other security information. Its meaning depends on its protocol.

| Dimension | Question | Examples |
| --- | --- | --- |
| Purpose | What is it for? | Access token, refresh token, ID token, client assertion, session identifier |
| Format | How is it represented? | Opaque string, JWT, XML assertion, binary ticket |
| Presentation | What must the caller prove? | Bearer possession, certificate binding, DPoP, request signature |
| Issuance | How does the caller obtain it? | Client credentials, token exchange, workload identity, human login |

Example: a five-minute signed JWT access token issued through client credentials and sent as Bearer belongs to all four dimensions.

!!! note "Definition: Bearer token"

    Whoever holds a valid bearer token can present it. The API does not require the holder to prove possession of a separate key.

!!! note "Definition: Sender-constrained token"

    The API requires proof that the caller holds the key associated with the token. A copied token alone is insufficient.

```mermaid
flowchart TD
    T[Access token] --> F{Format}
    F --> J[JWT]
    F --> O[Opaque]
    J --> B[Bearer or sender-constrained]
    O --> B
```

*Format does not determine the presentation method.* Both formats can support either model if the issuer and API implement the necessary checks.

## 2. Token purpose and client authentication

| Credential | Receiver and purpose | M2M guidance |
| --- | --- | --- |
| Access token | Resource API; limited access | Normal for OAuth APIs |
| Refresh token | Authorization server; obtain new access tokens | Normally absent in client credentials; authenticate again |
| ID token | OpenID Connect client; describes a human authentication event | Do not use as API access token |
| Client assertion | Token endpoint; proves client identity | Use short-lived signed assertions where supported |
| Authorization code | Token endpoint; one-time exchange after user authorization | Not a machine credential |
| Device code / user code | Device flow; coordinates human approval | Not unattended M2M |
| Session cookie | Application; identifies a web session | Useful for browser sessions, not default backend identity |
| API key / personal access token (PAT) | Provider API; credential with provider-defined meaning | Use narrowly scoped, expiring keys when required |
| Security token / ticket | Specific trust system, such as Kerberos or AWS | Follow that system's rules |

!!! note "Definition: Client authentication"

    Client authentication proves the identity of the OAuth client to the authorization server. It is separate from authentication or authorization at the protected API.

The token request can use HTTP Basic with a client ID and secret (client_secret_basic), form fields (client_secret_post), a signed assertion (private_key_jwt or client_secret_jwt), or mutual TLS. Supported options depend on the provider. Form secrets can leak if the form is logged. A signed private-key assertion avoids sharing a private signing key. RFC 9700 favors asymmetric client authentication where feasible.

The OAuth grant describes how access is obtained. Client credentials suits the application's own access. Token exchange (RFC 8693) can obtain a different token for a downstream target under policy. Authorization code with Proof Key for Code Exchange (PKCE) suits interactive user authorization. The old password grant must not be used; implicit flow is discouraged. Do not automate a human login instead of service identity.

### Worked token request

With a confidential client registered for orders.read, Billing sends this conceptual request over HTTPS:

```http
POST /token HTTP/1.1
Authorization: Basic <encoded-client-credentials>
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=orders.read
```

The authorization server checks the client and scope. It returns an access token with expiry. Basic in this request does not mean the protected API uses Basic. The next request can use Authorization: Bearer with the access token.

## 3. JWT versus opaque access tokens

!!! note "Definition: JWT, JWS and JWE"

    JSON Web Token (JWT) represents claims. JSON Web Signature (JWS) protects integrity and authenticity with a signature or message authentication code. JSON Web Encryption (JWE) protects confidentiality.

    A compact signed JWT usually has three dot-separated parts. A compact JWE has five. Encoding alone is not encryption or verification.

The following decoded payload is illustrative data, not a real token. The issuer creates it at an assumed time of 1,800,000,000 seconds since the Unix epoch.

```json
{
  "iss": "https://issuer.example.invalid",
  "sub": "billing-service",
  "aud": "order-service",
  "client_id": "billing-service",
  "iat": 1800000000,
  "exp": 1800000300,
  "jti": "sample-42",
  "scope": "orders.read"
}
```

- iss: issuer, the expected source.
- sub: subject, the represented identity.
- aud: audience, the intended recipient.
- iat: issue time; exp: expiry; nbf if present: earliest permitted use.
- jti: token identifier. It does not automatically prevent replay.
- scope: permitted operations. Roles and groups are provider-specific.

!!! note "Definition: JWK and JWKS"

    A JSON Web Key (JWK) represents cryptographic key material. A JSON Web Key Set (JWKS) contains keys. An API commonly retrieves public signing keys from a configured trusted issuer.

The header may contain a key identifier (kid), algorithm (alg) and type (typ). The API chooses its accepted algorithm and trusted issuer independently of the untrusted header. For RFC 9068 JWT access tokens, the type is at+jwt (or application/at+jwt); other providers have documented profiles. Never accept a key location supplied by an arbitrary token.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization Server
    participant O as Order Service
    B->>A: Client authentication and scope
    A-->>B: Signed JWT access token
    O->>A: Obtain trusted public keys
    A-->>O: JWKS
    B->>O: GET /orders/42 with token
    O->>O: Verify signature, claims and permission
    O-->>B: 200, order 42
```

*The API uses public keys; it does not need the issuer's private key.* Public keys can be cached. When the issuer rotates keys, the API needs controlled refresh. An unknown key must not cause unlimited remote requests. Old keys may need to remain available until old tokens expire.

### Opaque token: server-side validation

An opaque token might look like a random string. The API cannot extract its claims locally. With OAuth token introspection (RFC 7662), the API authenticates to the configured endpoint and submits the token. The server may respond with active=true, scope=orders.read and metadata. The API checks audience or documented resource binding and permission. If inactive, it denies access.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant O as Order Service
    participant A as Authorization Server
    B->>O: GET /orders/42 with opaque token
    O->>A: Authenticated introspection request
    A-->>O: Active, audience, scope
    O->>O: Check target and permission
    O-->>B: 200, order 42
```

| Decision | Signed JWT | Opaque + introspection |
| --- | --- | --- |
| Check each request | Local cryptographic checks | Remote check or controlled cache |
| Revocation | May remain usable until expiry unless extra checks exist | Introspection can reflect issuer state; caches delay changes |
| Issuer outage | Cached keys may allow valid tokens | Fresh introspection may fail |
| Disclosure | Signed claims are often readable | Holder cannot directly decode claims |

JWTs can also be introspected. Revocation is not instant by definition. Select expiry and cache policies based on risk.

### Worked validation result

At time 1,800,000,100, order-service receives the sample token. With a trusted valid signature and all required claims, the GET succeeds. At time 1,800,000,301 it is expired. If inventory-service receives it instead, the audience check fails even before expiry. If a valid token has only orders.write, the read request is denied.

### AWS mapping: same read request

Cognito issues an access token with the configured scope orders/read. API Gateway HTTP API JWT authorizer checks the signature, issuer, audience (or client_id when aud is absent), time claims and configured route scope. Protect routes individually. The gateway forwards a permitted GET. Application-level access to specific orders remains the application's responsibility. This authorizer is not a general opaque-token introspection feature.

```mermaid
flowchart TD
    C[Amazon Cognito] -->|Access token| B[Billing Service]
    B -->|Bearer GET| G[API Gateway JWT authorizer]
    G -->|Verified GET| O[Order Service]
    O -->|Order 42| G
```

If the route has the wrong scope configuration, a valid JWT does not fix that configuration. Prevent direct access that bypasses the gateway.

## 4. Proof of possession and request signing

A bearer token can be copied and replayed while valid. Additional proof can reduce this risk.

!!! note "Definition: Proof of possession (PoP)"

    The caller demonstrates that it controls a key. The verifier checks the proof and its connection to the credential or request.

| Method | Concrete request | Important check |
| --- | --- | --- |
| OAuth certificate-bound token (RFC 8705) | Billing sends token over mTLS | Certificate thumbprint matches token binding |
| DPoP (RFC 9449) | Billing sends DPoP token and signed DPoP proof | Match key binding, HTTP method and URI, proof time and replay policy, access-token hash |
| Mutual TLS alone | Both services present trusted certificates | Trust chain, service identity and permission |
| HTTP Message Signatures (RFC 9421) | Billing signs selected request components | Verify expected components, key, time and replay policy |
| HMAC request signing | Billing uses a shared secret to compute a message authentication code | Verify canonical request, freshness and key scope |
| AWS Signature Version 4 | Billing signs API request with AWS credentials | AWS verifies signature and IAM permission |

DPoP means Demonstrating Proof of Possession. In OAuth, the authorization server binds the access token to the client's public key. The resource server validates both token and proof. This does not encrypt the token or replace HTTPS. Using mTLS at the token endpoint does not automatically bind the returned token to a certificate.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization Server
    participant O as Order Service
    B->>A: Token request and key proof
    A-->>B: Token bound to public key
    B->>O: Token and request-specific proof
    O->>O: Verify token, key binding and proof
    O-->>B: 200 if authorized
```

*The copied token alone cannot satisfy the key proof.* The receiver must enforce replay checks. This is a conceptual DPoP-style sequence, not a complete implementation.

### AWS mapping: request signing

An ECS task role supplies Billing with temporary access key ID, secret access key and session token. The SDK credential provider obtains them. Billing signs GET /orders/42 with SigV4. API Gateway with IAM authorization checks the signed request and execute-api permission for that route. It forwards the request only if permitted.

```mermaid
flowchart TD
    R[ECS task role] -->|Temporary credentials| B[Billing Service]
    B -->|SigV4 GET| G[API Gateway IAM authorization]
    G -->|Permitted request| O[Order Service]
```

The AWS session token is one part of temporary signing credentials, not an OAuth bearer access token. IAM does not protect an arbitrary third-party API that does not implement AWS authorization. Use a supported signer rather than implementing SigV4 yourself.

## 5. Historical and enterprise mechanisms

Older does not always mean unsafe. A correctly configured Kerberos or mTLS deployment can be appropriate. Consider trust, key protection, scope, revocation and expiry.

| Mechanism | How it works | Where it fits / why to migrate |
| --- | --- | --- |
| HTTP Basic (RFC 7617) | Encoded username/password pair on each request | Legacy APIs or OAuth token endpoint over TLS; encoding is not secrecy |
| HTTP Digest (RFC 7616) | Challenge-response based on credentials | Older HTTP services; modern TLS and workload identity are usually simpler |
| Static API key | Random secret checked by API | Vendor integrations; avoid shared permanent keys and broad permissions |
| Personal access token (PAT) | Provider credential acting for a user | Personal tooling; prefer dedicated application identity for long-lived jobs |
| Session cookie | Client sends session identifier | Web sessions; do not copy employee sessions into backend jobs |
| Kerberos V5 | Key Distribution Center issues service tickets | Enterprise domains, databases and integrated authentication; use supported libraries |
| NTLM | Windows challenge-response authentication | Legacy compatibility; prefer Kerberos or modern identity where possible |
| OAuth 1.0 | Client signs requests with protocol credentials | Existing integrations; migrate when supported |
| SAML 2.0 | Security Assertion Markup Language; XML identity assertions | Federation and enterprise login; can support service exchanges, not a general REST bearer API standard |
| X.509 client certificate | Certificate and private-key proof | Public key infrastructure (PKI) and mTLS; automate renewal |
| Shared service account password | Service logs in with username/password | Legacy databases or systems; isolate, rotate, migrate |
| IP allowlist / VPN | Restrict reachable network locations | Defense in depth, not proof of individual workload identity |

OAuth is an authorization framework. Kerberos and mTLS can establish identity without OAuth tokens. A password, key, certificate or ticket can be a credential without being an OAuth access token.

### Other credentials outside REST

Not all backend communication uses HTTP. Secure Shell (SSH) public-key authentication can authenticate a deployment job to a server. Simple Authentication and Security Layer (SASL) is a framework for application protocols such as message brokers. Salted Challenge Response Authentication Mechanism (SCRAM) proves knowledge of a password-derived secret. Use the supported mechanism of the database or broker, not a custom OAuth replacement.

A SAML assertion can also be used in an OAuth grant or for client authentication under RFC 7522. This does not turn every SAML assertion into a bearer access token.

A capability URL is a URL that grants access to a particular resource. Amazon S3 presigned URLs and Azure Storage shared access signatures (SAS) are examples. They delegate a limited operation for a limited time. A copied URL may grant the same access until expiry or revocation conditions apply. Protect it like a secret. Do not confuse this designed URL mechanism with putting a normal OAuth bearer token in a URL.

### Recognize credentials on the wire

The following conceptual headers contain placeholders only. All three are sent over HTTPS in the corresponding protocol.

| Example | What the receiver checks |
| --- | --- |
| Authorization: Basic ENCODED_PAIR | The username and password |
| X-API-Key: EXAMPLE_KEY | Provider-specific key registration and permission |
| Authorization: Bearer EXAMPLE_TOKEN | Token validity and permission |
| Authorization: DPoP EXAMPLE_TOKEN plus DPoP proof header | Token, key binding and request-specific proof |
| Cookie: session=EXAMPLE_ID | The application session |

HTTP header names and values alone do not guarantee security. The server must implement the specified checks. For AWS, a presigned object URL is suitable for a temporary download but not for identifying Billing Service to every API.

## 6. Workload identity and federation

!!! note "Definition: Federation"

    A target system trusts credentials issued by another system under explicit rules. It can exchange a trusted identity statement for short-lived credentials.

A Kubernetes Pod can obtain a projected ServiceAccount token for a specific audience and lifetime. A target identity provider checks the token and maps it to a permitted role. Do not assume a token for the Kubernetes API is also valid for Order Service.

SPIFFE (Secure Production Identity Framework for Everyone) defines workload identities. SPIRE is an implementation. A workload can receive an X.509-SVID (certificate) or JWT-SVID (identity token). SVID means SPIFFE Verifiable Identity Document. Use the appropriate audience, trust domain and certificate validation. A JWT-SVID is not automatically an OAuth access token.

Federated access includes CI jobs exchanging OpenID Connect identity tokens for cloud roles, Kubernetes workload identity and AWS Security Token Service (STS) temporary credentials. The receiving trust policy restricts which workload can assume which role. Do not store permanent cloud keys in a CI repository.

## 7. Anti-patterns and how to repair them

These are intentionally bad conceptual examples. Do not deploy them.

| Bad example | Why it fails | Better approach |
| --- | --- | --- |
| Store one shared secret in every repository | Broad compromise and poor attribution | One identity per workload; secret manager or federation |
| Send bearer tokens in URLs | URLs can enter logs and history | Authorization header over HTTPS |
| Decode JWT and trust payload without verification | Claims can be fabricated | Verify with trusted key and fixed algorithms |
| Accept any signed token from the issuer | Token may target another API or be an ID token | Check audience and token profile |
| Use one all-access scope for every operation | Unnecessary privilege | Separate read/write and enforce object permissions |
| Use a human password/PAT for scheduled work | Employee departure or compromise breaks the integration | Service identity and short-lived credentials |
| Disable certificate verification to fix TLS | Caller can no longer trust the remote server | Fix certificate chain and hostname |
| Reuse a long-lived token or log it | Leakage extends unauthorized access | Short expiry, safe caching, redaction and rotation |
| Assume internal network is trusted | Compromised workload can call others | Authenticate and authorize service requests |
| Retry 401 and 403 indefinitely | Load and hidden authorization errors | Bounded retry only when recovery is possible; investigate configuration |

A signed JWT does not encrypt its contents. A client secret is not an access token. A valid token is not proof of business permission.

## Check your understanding

1. Is a bearer token always a JWT?
2. What happens when a JWT for order-service reaches inventory-service?
3. Why can a stolen DPoP-bound token be less useful than a stolen bearer token?
4. Which mechanism fits an old Windows domain service? Which fits an ECS job calling an IAM-protected API?

??? question "Show the answers"

    1. No. A bearer token may be opaque or JWT.
    2. A correct audience check rejects it.
    3. The receiver also requires proof from the bound key and checks request/replay conditions.
    4. Kerberos is a domain-oriented option; ECS task role credentials and SigV4 fit the AWS API.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Then implement the checks in [Level 3](../03-implementation/index.md).

Completion: draw both token validation paths, explain the four dimensions, choose a mechanism for three scenarios and predict 401 versus 403. No implementation evidence is inferred from reading.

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
