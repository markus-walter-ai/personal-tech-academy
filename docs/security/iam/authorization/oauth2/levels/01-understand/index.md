# OAuth 2.0: Understand

## What it is

OAuth 2.0 is a framework that lets an application get limited access to a protected API. The application does not show its long-term credential to every API. Instead it gets a short-lived access token from a trusted server and shows that token. OAuth is used by backend jobs, mobile apps and websites alike.

!!! tip "Key idea"

    OAuth separates getting access, from a trusted server, from using access, at the API.

## Overview

```mermaid
flowchart LR
    C[Client] -->|1. ask| A[Authorization server]
    C -->|2. token| R[Resource server]
    class C caller
    class A authority
    class R service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Who takes part?* The client gets a token from the authorization server and shows it to the resource server.

**Your path through this lesson** (15 minutes, no installation needed)

1. What problem does OAuth solve? (3 min)
2. Who takes part? (4 min)
3. How does a machine get access? (5 min)
4. Is OAuth a login protocol? (3 min)

You need only general knowledge of HTTP. **Example used in this lesson:** Billing Service, an unattended job, reads order 42 from Order Service.

## Step 1: What problem does OAuth solve?

!!! tip "Key idea"

    Instead of a permanent secret at every API, the client shows a short-lived token with limited rights.

Without OAuth, Billing Service would send its permanent secret to every API. Every API would need to store and check it. A leak at any API would expose it.

!!! note "Definition: Access token"

    An access token is a short-lived credential that says what a client may do at an API. **Example:** "read orders, valid 5 minutes".

| | Permanent secret at every API | OAuth access token |
|---|---|---|
| lifetime | months | minutes |
| rights | often everything | only what was granted |
| who sees the long-term secret | every API | only the authorization server |

*What changes with OAuth?* The long-term secret stays in one place; APIs see only short-lived, limited tokens.

??? question "Quick check: What problem does OAuth 2.0 solve?"

    It grants limited, delegated access without giving every API the client's long-term credential.

## Step 2: Who takes part?

!!! tip "Key idea"

    Four roles: the client asks, the authorization server decides, the resource server protects, the resource owner may grant.

!!! note "Definition: Authorization server"

    The authorization server registers clients, checks them and issues access tokens. **Example:** Keycloak, Okta, Amazon Cognito.

!!! note "Definition: Resource server"

    The resource server is the API that holds the data and accepts access tokens. **Example:** Order Service.

| Role | In the example |
|---|---|
| client | Billing Service |
| authorization server | the company's identity server |
| resource server | Order Service |
| resource owner | the shop, by policy (a user in other flows) |

*Who is who in the example?* With machine-to-machine access, no human resource owner takes part in the flow.

??? question "Quick check: Which component decides whether a token is issued?"

    The authorization server.

## Step 3: How does a machine get access?

!!! tip "Key idea"

    A machine uses the Client Credentials grant: it authenticates itself and receives a token for its own access.

!!! note "Definition: Grant"

    A grant is the way a client obtains a token. **Example:** Client Credentials for machines, Authorization Code for users.

!!! note "Definition: Scope"

    A scope names a permission inside a token. **Example:** `orders.read`.

```mermaid
sequenceDiagram
    participant B as Billing Service
    participant A as Authorization server
    participant O as Order Service
    B->>A: 1. client ID + secret, "orders.read"
    A-->>B: 2. access token, 5 min
    B->>O: 3. GET /orders/42 + token
    O-->>B: 4. 200, order 42
```

*Which credential goes where?* The secret only to the authorization server, the token only to the API.

A token with `orders.read` does not allow a delete. The API checks this.

!!! info "Optional: on AWS"

    Amazon Cognito can issue the token to a confidential client with a custom scope. An API Gateway JWT authorizer can check it before the request reaches Order Service.

??? question "Quick check: Which component receives the client credentials, and which the access token?"

    The authorization server receives the client credentials. The resource server receives the access token.

## Step 4: Is OAuth a login protocol?

!!! tip "Key idea"

    OAuth grants access to APIs; signing in users needs OpenID Connect on top.

!!! note "Definition: OpenID Connect (OIDC)"

    OpenID Connect is an identity layer on top of OAuth 2.0. It adds an ID token that tells the client who the user is.

| Token | For whom | Says |
|---|---|---|
| access token | the API | what the client may do |
| ID token (OIDC) | the client app | who the user is |

*Which token is for whom?* Never send an ID token to an API as if it were an access token.

A background job does not sign in as a person. It uses its own registered machine identity.

??? question "Quick check: Is OAuth 2.0 alone a user-authentication protocol?"

    No. OAuth grants access. OIDC adds a standard identity layer for user authentication.

## Putting it together

```mermaid
flowchart TD
    Q{Who needs access?} -->|a machine for itself| CC[Client Credentials]
    Q -->|an app for a user| AC[Authorization Code + PKCE]
    AC --> ID[+ OIDC for login]
    class CC,AC ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Which flow fits?* Machines use Client Credentials; user apps use Authorization Code, with OIDC when they also sign the user in.

**You can now:**

- explain why OAuth uses short-lived tokens
- name the four roles
- trace the two requests of Client Credentials
- tell an access token from an ID token

## Check your understanding

??? question "1. Why is a short-lived token better than a permanent secret at every API?"

    A leaked token works only briefly and with limited rights. The permanent secret stays at the authorization server.

??? question "2. Predict: Billing Service sends DELETE /orders/42 with a token that has only orders.read. Result?"

    The API rejects it, typically with 403. The scope does not allow deletion.

??? question "3. Spot the mistake: a backend accepts the user's ID token as proof of API access."

    The ID token is for the client app and describes the user. APIs must require an access token meant for them.

??? question "4. Classify: a nightly export job, and a web app where users sign in. Which flows?"

    The job uses Client Credentials. The web app uses Authorization Code with PKCE plus OIDC for login.

??? question "5. Transfer: why should a background job not use an employee's account?"

    The access would depend on a person, have too many rights and break when the person leaves. The job needs its own client.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Trace](../02-trace/index.md): the token request in detail, client authentication, lifecycle and delegation.
- Related: [Token validation](../../../../m2m-auth/access-token-validation/index.md) explains how the API checks the token.
- Overview: [M2M Authentication](../../../../m2m-auth/index.md)

## Sources

Checked 2026-12-12. Standards and official documentation; examples are not executed.

- [RFC 6749, OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749)
- [RFC 6750, Bearer token usage](https://www.rfc-editor.org/rfc/rfc6750)
- [RFC 9700, OAuth 2.0 security best current practice](https://www.rfc-editor.org/rfc/rfc9700)
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)
- [Amazon Cognito resource servers and M2M](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html)
