# Machine-to-Machine Authentication — Awareness

The Billing Service must read order 42 from the Order Service. A scheduled job starts the request at night. No person is present to enter a password. The Order Service must still reject requests from unknown applications.

This chapter uses the fictional [Order Service reference system](../../../../../reference-system/index.md). The Billing Service is a new illustrative caller. No real deployment is required.

**Time:** 30–40 min including practice. **Prior knowledge:** basic HTTP requests and responses. No OAuth or AWS knowledge required.

By the end, you can explain machine identity, trace a token request, distinguish identity from permissions, select an authentication approach, and interpret common access errors.

## 1. Who calls the API?

!!! note "Definition: Authentication and authorization"

    Authentication establishes who the caller is. Authorization determines what the caller may do.

    Example: Billing Service is the caller. It may read orders but may not delete them.

!!! note "Definition: Workload identity"

    A workload is a running application or job. A workload identity represents that application or job rather than a human user.

An Application Programming Interface (API) is a defined interface that another program can call. An Internet Protocol (IP) address identifies a network location. It is not reliable proof of a workload's identity. Several applications can share one address.

The Billing Service needs proof of its identity. The Order Service needs a rule that permits only the operations the caller requires.

## 2. OAuth 2.0 Client Credentials

OAuth 2.0 defines how an application obtains limited access to a protected resource. It is an authorization framework. In this flow, the caller authenticates to obtain access on its own behalf.

!!! note "Definition: Client credentials"

    Credentials are data or cryptographic proof used to establish identity. A client ID identifies a registered application. A client secret is confidential proof shared with the authorization server.

    A confidential client can protect its credentials. A mobile or browser application cannot reliably hide an embedded shared secret.

!!! note "Definition: Authorization server"

    The authorization server verifies the client and issues an access token if the request is permitted. The token endpoint is its interface for token requests.

!!! note "Definition: Access token, scope and bearer token"

    An access token represents granted access. A scope names a permission, such as orders.read. A bearer token can be used by whoever possesses it.

    A token may have an expiry time. It is not the same as the client secret.

### Generic example: read order 42

Initial state: the authorization server has registered Billing Service. It permits the orders.read scope. The Billing Service has its own client ID and protected client secret.

Transport Layer Security (TLS) protects the network connection. HTTPS is HTTP over TLS. Use HTTPS for both the token request and the API request.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization Server
    participant O as Order Service
    B->>A: 1. Authenticate and request orders.read
    A-->>B: 2. Access token (read only)
    B->>O: 3. GET /orders/42 with token
    O-->>B: 4. HTTP 200, order 42
```

*The client secret goes to the authorization server, not to the Order Service. The access token goes to the Order Service.*

1. Billing Service sends a request to the token endpoint with grant_type=client_credentials and scope=orders.read.
2. The authorization server checks the client credentials and the requested permission. It returns an access token if both checks succeed.
3. Billing Service sends the access token in the HTTP Authorization header.
4. Order Service validates the token and checks its permission. It returns the order if both checks succeed.

The following token response is an illustrative example, not a real credential.

```json
{
  "access_token": "EXAMPLE_NOT_A_REAL_TOKEN",
  "token_type": "Bearer",
  "expires_in": 300,
  "scope": "orders.read"
}
```

The value 300 means five minutes from issuance. The caller can reuse the token until it is close to expiry. It then requests a new access token. A client credentials response normally has no refresh token (a credential used to obtain another access token).

Illustrative API request:

```http
GET /orders/42 HTTP/1.1
Host: orders.example.invalid
Authorization: Bearer EXAMPLE_NOT_A_REAL_TOKEN
```

Illustrative result: HTTP 200 and a body containing {"id": 42}. The same token does not permit DELETE /orders/42. The API rejects that request.

### AWS example: Amazon Cognito and API Gateway

!!! note "Definition: Amazon Cognito and API Gateway"

    Amazon Cognito can issue OAuth access tokens. Amazon API Gateway receives API requests and can check tokens before forwarding requests to an application.

!!! note "Definition: JSON Web Token (JWT)"

    A JWT is a format for carrying claims, or statements about an identity and its permissions. A signed JWT allows a verifier to check its integrity and origin. A signature does not hide the contents.

A user pool is a Cognito directory and token issuer. An app client is the registration of an application. A resource server defines custom API permissions in Cognito. Configure a user pool with a domain, a confidential app client for Billing Service, and a resource server named orders. Give the app client the custom scope orders/read. This is the AWS spelling of the example permission.

Configure an API Gateway HTTP API route for GET /orders/{id}. Give its JWT authorizer the expected Cognito issuer, client ID as the audience setting for tokens without an aud claim, and the required orders/read scope. The authorizer is the component that decides whether the request can proceed.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant C as Amazon Cognito
    participant G as API Gateway
    participant O as Order Service
    B->>C: 1. Client credentials and orders/read
    C-->>B: 2. Signed access token
    B->>G: 3. GET /orders/42 with token
    G->>G: Check signature, issuer, audience or client ID, time and scope
    G->>O: 4. Forward permitted request
    O-->>G: Order 42
    G-->>B: HTTP 200, order 42
```

The gateway rejects a request that does not pass its checks. The Order Service still checks business rules, such as whether this caller may access this specific order. Prevent direct requests from bypassing the gateway.

**Limit:** Cognito client credentials use a shared client secret. Protect that secret, rotate it, and avoid unnecessary token requests. This is a conceptual architecture, not a deployed AWS system.

## How token terminology fits together

Access token describes the purpose of the credential. Bearer describes how a caller uses it. JWT describes a format. A single credential can be a JWT access token used as a bearer token. An opaque access token can also be a bearer token.

A sender-constrained token requires additional proof from the caller. Examples include a token bound to a client certificate and Demonstrating Proof of Possession (DPoP).

For the wider comparison and historical mechanisms, read [Level 2 — Understanding](../02-understanding/index.md). For an executable local example, read [Level 3 — Implementation](../03-implementation/index.md).

## 3. What does the API validate?

A signed token can contain the issuer (who issued it), intended audience (who may accept it), expiry time and permissions. The API must trust the issuer and verify the token before it relies on these claims. It must also enforce the required permission.

| Check | Example |
| --- | --- |
| Signature | Does a trusted signing key verify the token? |
| Issuer | Did the configured authorization server issue it? |
| Audience | Is the token intended for this API, or does the provider's documented client-binding rule match? |
| Expiry | Is the token still valid now? |
| Scope | Does it permit orders.read? |

Not every OAuth access token is a JWT. An opaque token is a value whose meaning the API cannot read directly. The API can use a trusted token validation service to check such a token. Do not assume that decoding a JWT verifies its signature.

For the sample bearer token, typical HTTP responses are:

| Situation | Expected result |
| --- | --- |
| Valid token with orders.read | 200 — access granted |
| Missing, expired or invalid token | 401 — authentication required or failed |
| Valid token without the required scope | 403 — insufficient permission |

The API's implementation determines the exact response. For the AWS example, configure the DELETE route separately to require a delete permission. Never treat a successful token request as proof that all later API calls will succeed.

## 4. Alternatives: how can a machine prove its identity?

!!! note "Definition: Mutual TLS (mTLS)"

    In mutual TLS, both parties use certificates and prove that they hold the corresponding private keys. A certificate binds a public key to an identity under a trust arrangement.

    A private key must remain secret. A public key can be shared.

A client certificate can identify Billing Service to the Order Service over a protected connection. Order Service still needs a permission rule. A trusted certificate does not automatically grant access to all orders.

OAuth and mTLS can also work together. An authorization server can use mTLS to authenticate a client. It can bind an access token to the client's certificate so that token possession alone is not sufficient.

A signed client assertion (private_key_jwt) is another OAuth client authentication method. The client signs a statement with its private key instead of sharing a secret. The authorization server verifies it with the corresponding public key. These methods use different keys for signing and verification. This is called asymmetric cryptography. RFC 9700 recommends such client authentication methods when feasible.

### Generic example: platform-issued credentials

A trusted runtime can assign an identity to Billing Service when it starts. The runtime can deliver temporary credentials to that workload. Billing Service uses the credentials to authenticate a request to the Order Service. A permission rule allows GET /orders/42 but not DELETE /orders/42.

This avoids storing a permanent access key in application source code. It does not remove the need to protect the running application.

### AWS example: ECS task role and IAM

!!! note "Definition: AWS Identity and Access Management (IAM)"

    IAM manages AWS identities and permissions. A role is an identity with permissions that an authorized workload can use.

!!! note "Definition: ECS task role and Signature Version 4 (SigV4)"

    Amazon Elastic Container Service (ECS) runs containerized workloads. A task role provides temporary AWS credentials to the application in an ECS task.

    SigV4 uses AWS credentials to sign a request so AWS can check its origin and integrity.

An alternative design runs Billing Service in an ECS task. Configure API Gateway to require IAM authorization instead of a Cognito JWT on the protected route. Give the Billing Service task role execute-api permission to invoke only the GET route. Its client signs the API request using the temporary credentials.

```mermaid
flowchart TD
    R[ECS task role] -->|Temporary credentials| B[Billing Service]
    B -->|Signed GET /orders/42| G[API Gateway with IAM]
    G -->|Permitted request| O[Order Service]
    O -->|Order 42| G
    G -->|HTTP 200| B
```

IAM evaluates whether the signed request is permitted. API Gateway forwards an allowed request. An application can use the AWS Software Development Kit (SDK) credential provider to retrieve task credentials. The HTTP client must support SigV4 signing for the API request.

**Limit:** An IAM role does not automatically authenticate a request to an arbitrary HTTP API. The target must support AWS request signing and authorization, or use another mechanism. The Order Service still enforces its business rules.

### Which approach fits?

| Approach | Small example | Main limitation |
| --- | --- | --- |
| OAuth client credentials | Billing Service exchanges proof for read token | Token validation and credential lifecycle |
| mTLS | Both services present trusted certificates | Certificate trust, rotation and permission mapping |
| Runtime identity / AWS IAM | ECS task signs request with temporary AWS credentials | Target must support the mechanism |

These are not mutually exclusive. Choose based on the trust boundary and target API. Prefer short-lived credentials and the smallest necessary permissions.

## 5. What can go wrong?

- The client secret leaks: disable or rotate the affected credential. Investigate previously issued tokens, which may remain valid until expiry.
- The token expires: obtain a new one. Do not retry a rejected request indefinitely.
- The authorization server is unavailable: a locally validated token can continue to work until expiry if the API has the keys and other validation data it needs. New token requests can fail.
- The permissions are wrong: a valid token may still receive a 403. Check the granted scope and the API rule.
- The application logs a bearer token: someone who obtains the token may be able to use it. Do not log secrets or tokens.

!!! note "Definition: Least privilege"

    Grant only the permissions the workload needs. Billing Service needs read access, not administrative access.

## Check your understanding

1. Why does Billing Service need a separate identity instead of a human account?
2. Which server receives the client secret? Which receives the access token?
3. Billing Service has orders.read. What happens when it attempts to delete order 42?
4. Which design allows an ECS task to call an IAM-protected HTTP API without a permanent AWS access key?

??? question "Show the answers"

    1. Its identity is independent of a person. Permissions and credentials can be managed for that workload.
    2. The authorization server receives the client credentials. The protected API receives the access token.
    3. The API refuses deletion because the scope does not grant that operation. For insufficient scope, 403 is typical.
    4. Give the ECS task an IAM role and sign the request with its temporary credentials.

## Summary and practice

You can now trace the two OAuth requests, distinguish authentication and authorization, and explain why IAM and mTLS are alternatives or complements.

[Practice](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Attempt the questions before reading their separate solutions.

Completion criterion: explain the four steps without the diagram and predict the result of an expired token and a missing scope. No runtime competence is inferred from reading.

## Sources

Consulted 2026-12-09. Standards and official AWS documentation; no live AWS deployment or code execution.

- [RFC 6749, OAuth 2.0, section 4.4](https://www.rfc-editor.org/rfc/rfc6749#section-4.4), October 2012.
- [RFC 6750, bearer tokens and errors](https://www.rfc-editor.org/rfc/rfc6750), October 2012.
- [RFC 9700, OAuth security best current practice](https://www.rfc-editor.org/rfc/rfc9700), January 2025.
- [RFC 8705, mutual TLS and certificate-bound access tokens](https://www.rfc-editor.org/rfc/rfc8705), February 2020.
- [Amazon Cognito M2M authorization](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html).
- [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html).
- [ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html).
- [API Gateway IAM authorization](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html).
