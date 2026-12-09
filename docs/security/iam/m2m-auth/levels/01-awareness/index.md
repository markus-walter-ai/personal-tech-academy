# Machine-to-Machine Authentication — Awareness

## What it is

Machine-to-machine authentication (M2M Auth) allows software to identify itself to other software. No human needs to sign in for the machine identity itself. A user may still initiate an operation. The service can act for itself or carry separate verified user context. See the [IAM identity contexts](../../../index.md).

Why is this necessary? A service must not give private data to every application that can reach it. It needs a way to distinguish permitted applications from unknown ones.

!!! note "Definition: Authentication and authorization"

    Authentication establishes who the caller is. Authorization decides what that caller may do.

    Example: a known service may read data but must not delete it.

!!! note "Definition: Credentials"

    Credentials are data or cryptographic proof used to establish identity. A password, secret key or private-key proof can serve this purpose.

## Overview

There are four useful families. Learn the idea first. The names are examples of real mechanisms; you do not need their details yet.

| Approach | How it works | Examples |
| --- | --- | --- |
| Shared secret | The caller presents a secret or proves it knows one. | Password, API key, Basic Auth |
| Token | The caller presents a credential issued by a trusted authority. | OAuth access token, Kerberos ticket |
| Key or certificate | The caller proves it holds a key. | Mutual TLS, signed request |
| Platform identity | The runtime supplies credentials to the application. | AWS IAM role, Kubernetes identity |

A system can combine these approaches. For example, an application can use a certificate to obtain a token.

```mermaid
flowchart TD
    A[Application] -->|Request with proof| B[Protected service]
    B --> C{Identity and permission OK?}
    C -->|Yes| D[Return data]
    C -->|No| E[Reject request]
```

*Every approach must provide a basis for a trust decision.* The protected service accepts the request only if the identity and permission checks pass.

**Reading path:** 20–30 min including a short check. First understand a direct secret, then why a token helps, then the alternatives. No OAuth or AWS knowledge is required.

??? question "Quick check: Is authentication the same as authorization?"

    No. Authentication establishes identity. Authorization checks what the caller may do.

## Worked problem: why direct access is not enough

This is a fictional example, not a production design. Application A is Billing Service, a reporting job allowed to read orders. Application C is an unknown application. The Order Service is the receiving API (Application Programming Interface).

Both callers send the same HTTP request, GET /orders/42. At first, the Order Service has no authentication and simply returns order 42 to any reachable caller. It cannot tell the permitted job from the unknown application.

```mermaid
flowchart TD
    A[Application A] -->|GET order 42| O[Order Service without checks]
    C[Unknown Application C] -->|GET order 42| O
    O -->|Same response| A
    O -->|Same response| C
```

*The same request yields the same private data in this deliberately unsafe example.* The desired result is 200 for A and rejection for C.

### Step 1: Give each caller a secret

A simple API key is a secret string assigned to a caller. The receiver registers the key and its permitted actions. A sends its own key. C has no key. The server validates the credential before returning data. It also checks read permission.

```http
GET /orders/42 HTTP/1.1
Host: orders.example.invalid
X-API-Key: EXAMPLE_KEY
```

This is an illustrative header, not a usable credential. Both requests must use HTTPS (HTTP over Transport Layer Security). With a valid read key, A gets order 42. With no valid key, C is rejected (401 in this example).

```mermaid
flowchart TD
    A[Application A] -->|GET with valid key| O[Order Service]
    C[Application C] -->|GET without key| O
    O -->|200 order 42| A
    O -->|401 rejected| C
```

The key identifies a registered caller by possession. It does not prove which running process actually holds it. If C steals A's key, it may impersonate A until that key is disabled. Learn storage, rotation and Basic Authentication in the [shared secrets chapter](../../shared-secrets/index.md).

### Step 2: Separate identity proof from API access

Now imagine ten APIs. Each must know which caller is allowed. Distributing every permanent secret to every API increases management effort and the impact of a leak. One alternative is to let a trusted authority verify the caller once and issue a limited credential, a token. The caller presents the token to the API instead of its original secret. The API can verify a token against shared trust rules.

If the token is valid for five minutes and grants read access only, the API can reject a request after expiry or for a different operation. A bearer token can be presented by whoever possesses it. A copied bearer token can still be used during its lifetime. The permanent client credential still needs protection. This is a trade-off, not an automatic security guarantee.

### Step 3: Require key proof, or let the runtime manage identity

To reduce reliance on copyable secrets, the caller can prove that it controls a private key. A certificate binds a public key to an identity. Mutual TLS can authenticate both peers during connection setup. A token can also require separate key proof.

In cloud or container systems, the runtime may supply temporary credentials to the application. This can remove a permanent credential from the application's configuration, but the platform trust policy and target permissions remain essential.

??? question "Quick check: Why is a short-lived token not a complete solution?"

    It reduces the useful lifetime of a copied token but does not stop someone from using a valid bearer token during that time. The issuer, API checks and original credentials still need protection.

## What is an access token?

!!! note "Definition: Access token"

    An access token represents granted access to a protected resource. It can expire and can restrict what the caller may do.

!!! note "Definition: OAuth 2.0 Client Credentials"

    OAuth 2.0 is a framework for granting limited access. Client Credentials is the OAuth grant for a confidential application acting on its own behalf.

    A confidential application can protect its credentials. A browser or mobile application cannot reliably hide an embedded shared secret.

## Worked example: two fictional backend services

We continue the fictional example with Application A (Billing Service) and Order Service. It is not a real deployment.

- **Billing Service:** the caller. It needs to read one order.
- **Order Service:** the protected API. It stores or returns order information.
- **Authorization server:** the trusted component that issues access tokens.

Billing Service is registered at the authorization server. It has a client ID (its registered name) and a client secret (confidential proof). It is permitted to read orders. It must not delete orders.

!!! note "Definition: Scope"

    A scope names a requested or granted access permission. In this example, orders.read means permission to read orders.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization Server
    participant O as Order Service
    B->>A: 1. Client credentials, orders.read
    A-->>B: 2. Access token
    B->>O: 3. GET /orders/42 with token
    O-->>B: 4. 200, order 42
```

*There are two requests, not one.* The first obtains a token; the second uses it.

1. Billing Service authenticates at the authorization server and requests the read scope.
2. The authorization server issues a token if the client and permission checks pass.
3. Billing Service sends the access token to Order Service.
4. Order Service validates it and checks permission. It returns order 42 if both checks pass.

The client secret goes to the authorization server. The access token goes to the protected API. Use HTTPS (HTTP over Transport Layer Security) to protect both connections.

The first request uses the OAuth grant named client_credentials. A successful response could contain the following data. Bearer means that possession of a valid token is enough to present it. This is a fictional response with a placeholder token.

```json
{
  "access_token": "EXAMPLE_TOKEN",
  "token_type": "Bearer",
  "expires_in": 300,
  "scope": "orders.read"
}
```

The expiry is 300 seconds, or five minutes. When the token is about to expire, Billing Service can request another one. This grant normally does not return a refresh token. A refresh token is a credential used to obtain new access tokens.

### What does Bearer mean?

A bearer token grants access to whoever holds it, provided the token is valid and permits the requested operation. The API does not require separate proof of a private key.

Here is an illustrative HTTP request. The token is a placeholder, not a real credential.

```http
GET /orders/42 HTTP/1.1
Host: orders.example.invalid
Authorization: Bearer EXAMPLE_TOKEN
```

The example token is valid for five minutes and has orders.read. The expected response is HTTP 200 with order 42. A DELETE request with the same read-only token is not authorized.

??? question "Quick check: Which credential goes to Order Service?"

    The access token, not the client secret. Billing Service used the secret to obtain the token from the authorization server.

### Where does JWT fit?

JWT means JSON Web Token. It is a format for representing statements called claims. A signed JWT can let an API verify who issued it and whether its contents changed. A signature does not hide the contents.

An opaque token is a value whose meaning the API cannot extract directly. The API can ask a trusted validation service about it.

**Remember:** Access token is the purpose. Bearer is the presentation method. JWT or opaque describes the format. A single token can be all of: access token, JWT and bearer token.

### Optional AWS example: the same request

Amazon Cognito can issue the access token. Amazon API Gateway can check it before forwarding the request to Order Service. Configure a confidential Cognito client and the orders/read scope. Configure the API route with the trusted issuer, audience or documented client ID binding, and required scope. The application still checks access to the individual order. Do not allow direct requests that bypass the gateway.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant C as Cognito
    participant G as API Gateway
    participant O as Order Service
    B->>C: Request read token
    C-->>B: Access token
    B->>G: GET with token
    G->>O: Forward permitted GET
    O-->>G: Order 42
    G-->>B: 200, order 42
```

*The gateway checks the token and scope; Order Service checks business permissions.* This is a conceptual mapping, not a deployed system.

## What other approaches exist?

!!! note "Definition: Mutual TLS (mTLS)"

    Mutual TLS lets both systems prove their identities with certificates and corresponding private keys during connection setup.

With mTLS, Billing Service can prove its identity directly to Order Service. A trusted certificate does not automatically grant permission to read or delete an order.

Another option is platform identity. A workload is a running application or job. The platform supplies temporary credentials to that workload.

### Optional AWS example: platform credentials

Amazon Elastic Container Service (ECS) runs applications in containers. An ECS task role supplies temporary AWS credentials to an application. AWS Identity and Access Management (IAM) defines the permitted actions.

Billing Service can sign its GET request with the temporary credentials using AWS Signature Version 4 (SigV4). API Gateway with IAM authorization checks the signature and the permission for that route. No permanent AWS access key in application source is necessary.

```mermaid
flowchart TD
    R[ECS task role] -->|Temporary credentials| B[Billing Service]
    B -->|Signed GET| G[API Gateway with IAM]
    G -->|Permitted GET| O[Order Service]
```

*The target must support AWS signing and authorization.* A task role does not automatically protect arbitrary HTTP APIs.

## What happens if something goes wrong?

| Situation in the token example | Typical result |
| --- | --- |
| Valid token with read permission | HTTP 200 |
| Missing, expired or invalid token | HTTP 401 |
| Valid token without required permission | HTTP 403 |

Exact responses depend on the protocol and API. Do not keep retrying a request with missing permission. Do not log tokens or store permanent secrets in source code. Grant only the permissions needed (least privilege).

## Check your understanding

1. What is the difference between authentication and authorization?
2. Which server receives the client secret? Which receives the access token?
3. Is every bearer token a JWT?
4. Why does a valid read-only token not permit deletion?
5. What AWS mechanism supplies temporary credentials to an ECS task?

??? question "Show the answers"

    1. Authentication establishes identity. Authorization checks permission.
    2. The authorization server receives the client credentials. The protected API receives the access token.
    3. No. Bearer describes presentation; JWT describes format.
    4. The scope does not grant deletion. HTTP 403 is typical for insufficient scope.
    5. An ECS task role. The caller can sign requests to an IAM-protected API with its temporary credentials.

## Next step

[Practice](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Continue to [Level 2](../02-understanding/index.md) when you can explain the two requests without the diagram.

For separate technical explanations, return to the [technology map](../../index.md). The [reference system](../../../../../reference-system/index.md) is fictional. [Level 2](../02-understanding/index.md) covers detailed validation, older mechanisms and alternatives.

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

