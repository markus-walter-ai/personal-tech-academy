# Machine-to-Machine Authentication: Understand

## What it is

Machine-to-machine authentication lets one program prove to another program who it is. No person types a password. Backend services, batch jobs and scripts use it every time they call an API. Without it, a service cannot tell a trusted caller from a stranger. It would hand private data to anyone who can reach it.

!!! tip "Key idea"

    A service answers only a program that proves who it is and is allowed to do the request.

## Overview

Every approach follows the same pattern. The caller sends a proof with its request. The service checks two things before it answers.

```mermaid
flowchart TD
    C[Caller] -->|request + proof| S[Protected service]
    S --> W{Who is calling?}
    W -->|known| A{Allowed?}
    A -->|yes| R[Answer]
    W -->|unknown| X[Reject]
    A -->|no| X
    class C caller
    class S service
    class R ok
    class X fail
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*What does every protected service check?* First the identity of the caller, then its permission.

The proof can take four forms:

- **Shared secret:** the caller sends a secret that only it and the service know.
- **Token:** a trusted third party gives the caller a short-lived pass.
- **Certificate:** the caller proves that it owns a private key.
- **Platform identity:** the cloud or cluster gives the program its identity automatically.

**Your path through this lesson** (25 minutes, no installation needed)

1. Why must a service know who is calling? (4 min)
2. How does a shared secret help? (4 min)
3. Why use a token instead? (7 min)
4. What happens when the proof is wrong? (4 min)
5. What other options exist? (4 min)

You only need general knowledge of HTTP requests.

**Example used in this lesson:** a fictional online shop. *Billing Service* is a reporting job. It wants to read orders from *Order Service*, an internal API.

## Step 1: Why must a service know who is calling?

!!! tip "Key idea"

    A service must first check who is calling and then check what that caller may do.

Order Service answers `GET /orders/42` with the details of order 42. At first it has no check at all. Billing Service gets the order. But an unknown program on the same network gets it too.

Order Service needs two separate checks.

!!! note "Definition: Authentication"

    Authentication checks **who** the caller is. **Example:** "This request comes from Billing Service."

!!! note "Definition: Authorization"

    Authorization checks **what** the caller may do. **Example:** "Billing Service may read orders, but not delete them."

```mermaid
flowchart LR
    B[Billing Service] -->|GET /orders/42| O[Order Service<br/>no checks]
    U[Unknown program] -->|GET /orders/42| O
    O -->|order 42| B
    O -->|order 42| U
    class B caller
    class U fail
    class O service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Why is a service without checks a problem?* Both callers send the same request and both get the private data.

??? question "Quick check: A caller is known, but tries to delete an order. Which check stops it?"

    Authorization. Authentication only answers who is calling. Authorization decides if that caller may delete.

## Step 2: How does a shared secret help?

!!! tip "Key idea"

    A secret key lets the service recognize a caller. But anyone who copies the key can pretend to be that caller.

The simplest proof is a secret that both sides know. Order Service gives Billing Service its own key. Order Service also stores which actions this key allows.

!!! note "Definition: Credential"

    A credential is the proof a caller presents. **Example:** a password, a secret key or a certificate.

!!! note "Definition: API key"

    An API key is a long secret string that identifies one calling program.

Billing Service now sends its key in a header:

```http title="HTTP request: API call with an API key"
GET /orders/42 HTTP/1.1
Host: orders.example.com
X-API-Key: EXAMPLE_KEY_BILLING
```

| Caller | Sends | Result |
|---|---|---|
| Billing Service | valid key with read permission | 200, order 42 |
| Unknown program | no key | 401, rejected |

*What changes with a key?* Order Service can now tell the two callers apart.

!!! warning "A key can be copied"

    Whoever holds the key counts as the caller. If the key leaks, for example in a log file, an attacker can use it until you replace it.

??? question "Quick check: Why must you send an API key over HTTPS only?"

    HTTPS encrypts the connection. Over plain HTTP, anyone on the network path can read and copy the key.

## Step 3: Why use a token instead?

!!! tip "Key idea"

    The caller proves its identity once to a trusted server and then shows a short-lived token to every API.

Now imagine ten internal APIs. With keys, every API must store and protect every caller's key. One leak can affect all of them. A token solves this. A central server checks the caller's secret once. It then hands out a short-lived pass that the APIs can verify.

!!! note "Definition: Authorization server"

    An authorization server checks a caller's credentials and issues access tokens. **Example:** Keycloak, Okta or Amazon Cognito.

!!! note "Definition: Access token"

    An access token is a short-lived pass that says what the caller may do. Most access tokens are *bearer* tokens: whoever holds the token can use it.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization server
    participant O as Order Service
    B->>A: 1. client ID + secret, "orders.read"
    A-->>B: 2. access token (valid 5 min)
    B->>O: 3. GET /orders/42 + access token
    O-->>B: 4. 200, order 42
```

*Which credential goes where?* The secret goes only to the authorization server. Order Service only sees the token.

The answer in step 2 looks like this:

```json title="HTTP response body: the access token (JSON)"
{
  "access_token": "EXAMPLE_TOKEN",
  "token_type": "Bearer",
  "expires_in": 300,
  "scope": "orders.read"
}
```

In step 3, Billing Service sends the token in the standard header `Authorization: Bearer EXAMPLE_TOKEN`. After 300 seconds the token expires and Billing Service requests a new one. This flow is called *OAuth 2.0 Client Credentials*. The [OAuth 2.0 topic](../../../authorization/oauth2/index.md) explains it in detail.

!!! warning "Short-lived does not mean safe"

    A copied token still works until it expires. Keep tokens out of logs, and protect the client secret like a password.

??? question "Quick check: Why does a short token lifetime reduce the damage of a leak?"

    An attacker can use a stolen token only for a few minutes. A stolen API key often works for months.

## Step 4: What happens when the proof is wrong?

!!! tip "Key idea"

    A missing or invalid token gives 401; a valid token without the right permission gives 403.

A valid token does not allow everything. It carries a list of permissions.

!!! note "Definition: Scope"

    A scope is a named permission inside a token. **Example:** `orders.read` allows reading orders, but not deleting them.

Order Service checks each request in this order:

| Request from Billing Service | Check that fails | Typical result |
|---|---|---|
| `GET` with valid token, scope `orders.read` | none | 200, order 42 |
| `GET` without token | authentication | 401 Unauthorized |
| `GET` with expired token | authentication | 401 Unauthorized |
| `DELETE` with valid token, scope `orders.read` | authorization | 403 Forbidden |

*Which check fails, and what does the caller see?* 401 means "I don't know who you are". 403 means "I know you, but you may not do this".

When Billing Service gets a 403, a retry does not help. It needs a token with a different scope.

??? question "Quick check: Billing Service gets 401 after running fine for an hour. What is the likely cause?"

    Its token has expired. It must request a new token from the authorization server.

## Step 5: What other options exist?

!!! tip "Key idea"

    A caller can also prove that it owns a private key, or the platform can supply its identity.

Secrets and bearer tokens share one weakness: a copy works like the original. Two other approaches avoid permanent secrets in the application.

!!! note "Definition: Mutual TLS (mTLS)"

    With mutual TLS, both sides show a certificate when they open the connection. Each side proves that it owns the matching private key.

!!! note "Definition: Platform identity"

    With platform identity, the runtime (a cloud service or a Kubernetes cluster) gives the program temporary credentials. The program stores no permanent secret.

| Approach | What the caller proves | Main risk |
|---|---|---|
| API key | "I know the secret" | copied key works for a long time |
| Access token | "A trusted server gave me this pass" | copied token works until it expires |
| Mutual TLS | "I own this private key" | stolen private key, certificate management |
| Platform identity | "The platform vouches for me" | too broad permissions on the platform |

*How do the approaches differ?* They differ in what the caller must keep secret and what an attacker can copy.

All four only answer *who* is calling. The service must still check *what* the caller may do. Systems often combine approaches. For example, a service can use its platform identity to get an access token.

!!! info "Optional: what this looks like on AWS"

    On Amazon ECS, a *task role* gives a container temporary AWS credentials. Billing Service signs its requests to an IAM-protected API with these credentials. No permanent access key is stored in the code. The [workload identity topic](../../workload-identity/index.md) shows the details.

??? question "Quick check: Does a valid certificate allow Billing Service to delete orders?"

    No. The certificate only proves identity. Order Service still needs an authorization check.

## Putting it together

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization server
    participant O as Order Service
    B->>A: client ID + secret, "orders.read"
    A-->>B: access token
    B->>O: GET /orders/42 + token
    Note over O: 1. Token valid? Otherwise 401
    Note over O: 2. Scope allows GET? Otherwise 403
    O-->>B: 200, order 42
```

*What happens from secret to answer?* Billing Service trades its secret for a token. Order Service checks identity, then permission, then answers.

**You can now:**

- explain the difference between authentication and authorization
- explain why a token is better than giving every API a shared key
- say which server receives the client secret and which receives the token
- predict 200, 401 or 403 for a request
- name mutual TLS and platform identity as alternatives

## Check your understanding

??? question "1. What is the difference between authentication and authorization?"

    Authentication checks who the caller is. Authorization checks what that caller may do.

??? question "2. Which server receives the client secret, and which receives the access token?"

    The authorization server receives the client secret. The protected API (Order Service) receives the access token.

??? question "3. Billing Service sends DELETE /orders/42 with a valid token that has the scope orders.read. What happens, and why?"

    Order Service returns 403 Forbidden. The token proves identity, but its scope does not allow deleting.

??? question "4. Spot the mistake: a team stores one API key in the code of all ten of its services, so that every service can call every other service. What is wrong?"

    One leak exposes all services. No service can tell the others apart, so permissions cannot differ. Each caller needs its own identity, ideally short-lived tokens or platform identity.

??? question "5. Why is a short-lived access token not a complete protection?"

    A copied bearer token still works until it expires. The client secret and the authorization server must also be protected.

??? question "6. A new nightly job must read invoices from a payment API. It runs in a cloud platform that supports platform identity. Which approach avoids storing a secret in the job?"

    Platform identity. The platform supplies temporary credentials to the job. The payment API still checks the job's permission.

??? question "7. Is every access token a JWT?"

    No. *Bearer* describes how the token is used: whoever holds it can present it. JWT is one possible format for a token. The [token validation topic](../../access-token-validation/index.md) explains token formats.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: go deeper into each technology at Level 2 (below), then compare them in [Decide](../03-decide/index.md).
- Technologies, each with its own levels: [Shared secrets](../../shared-secrets/index.md) · [OAuth 2.0](../../../authorization/oauth2/index.md) · [Token validation](../../access-token-validation/index.md) · [Mutual TLS](../../mutual-tls/index.md) · [Workload identity](../../workload-identity/index.md)
- The [reference system](../../../../../reference-system/index.md) describes the fictional online shop.

## Sources

Checked 2026-12-12. Standards and official AWS documentation; the examples are not executed.

- [RFC 6749, OAuth 2.0, section 4.4 (Client Credentials)](https://www.rfc-editor.org/rfc/rfc6749#section-4.4)
- [RFC 6750, Bearer token usage and error codes](https://www.rfc-editor.org/rfc/rfc6750)
- [RFC 9110, HTTP semantics: 401 and 403](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.2)
- [RFC 9700, OAuth 2.0 security best current practice](https://www.rfc-editor.org/rfc/rfc9700)
- [RFC 8705, Mutual TLS for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8705)
- [Amazon ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)
- [API Gateway IAM authorization](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html)
