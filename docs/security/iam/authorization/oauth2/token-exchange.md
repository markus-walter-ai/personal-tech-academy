# Token Exchange and Downscoping

## What it is

A service often receives a user's token and must then call another API for that user. This page answers one question: **how does the service get a suitable token for the next API, and why does it not simply forward the first one?** It follows one request of an AI agent through a Model Context Protocol (MCP) server to an API, with every token and every check.

[Level 2, Step 4](levels/02-trace/index.md) introduces token exchange in short form. This page is the detailed version.

!!! tip "Key idea"

    Each token is made for one receiver. When a request moves to the next receiver, the service trades the token for a new one, with only the rights that the next step needs.

## Overview

```mermaid
flowchart TD
    A[Agent program] -->|Token A:<br/>only for the MCP server| M[MCP server]
    M -->|Token A + own proof| L[Authorization server]
    L -->|Token B:<br/>only for Order Service| M
    M -->|Token B| O[Order Service]
    class L authority
    classDef authority fill:#f4edff,stroke:#7544ae,color:#172b46
```

*Who holds which token?* The agent program holds Token A. Only the MCP server and Order Service see Token B.

**Example used on this page:** Alice asks the shop's support agent: "Where is order 42?" The agent has one tool, `get_order`. An MCP server offers this tool and calls Order Service.

| Part | What it is | OAuth role |
|---|---|---|
| language model | proposes a tool call as text | none; it never sees a token |
| agent program | the code around the model; the MCP client | client |
| MCP server | offers `get_order`; calls Order Service | resource server for Token A, client for the exchange |
| authorization server | signs users in and issues tokens, for example Keycloak | authorization server |
| Order Service | owns the orders | resource server for Token B |

*Does "the agent" handle tokens?* The program does. The model does not. Text in the model's context can leak, so no token belongs there.

## The flow in detail

### Part 1: Alice signs in, the model proposes a call

```mermaid
sequenceDiagram
    participant L as Authorization server
    participant A as Agent program
    participant M as Model
    A->>L: 1. sign-in of Alice (code + PKCE)
    L-->>A: 2. ID token, Token A
    A->>M: 3. question, no token
    M-->>A: 4. proposal: get_order(42)
```

*What does the model return?* Only a proposal. The agent program checks its policy before anything runs.

| Token | Audience | Used for |
|---|---|---|
| ID token | the agent program | show who signed in; it stays there |
| Token A | the MCP server | call the MCP server |

### Part 2: the MCP server trades the token

```mermaid
sequenceDiagram
    participant A as Agent program
    participant M as MCP server
    participant L as Authorization server
    A->>M: 5. tools/call + Token A
    M->>M: 6. check Token A
    M->>L: 7. Token A + own proof
    L-->>M: 8. Token B
```

**Step 5.** The agent program sends Token A in the header of every HTTP request, never in the URL.

```http title="HTTP request: MCP tool call with Token A (shortened)"
POST /mcp HTTP/1.1
Host: mcp.shop.example
Authorization: Bearer <Token A>
Content-Type: application/json

{"jsonrpc": "2.0", "id": 1, "method": "tools/call",
 "params": {"name": "get_order", "arguments": {"order_id": 42}}}
```

**Step 6.** The MCP server checks signature, issuer, expiry, scope and audience. If the audience is not this MCP server, it answers 401.

**Step 7.** The MCP server calls the token endpoint. There is no special exchange API: it is the same endpoint that issues all tokens, with another grant type.

```http title="HTTP request: token exchange (one field per line for reading)"
POST /token HTTP/1.1
Host: auth.shop.example
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:token-exchange
&subject_token=<Token A>
&subject_token_type=urn:ietf:params:oauth:token-type:access_token
&audience=order-service
&scope=orders.read
&client_id=mcp-orders
&client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer
&client_assertion=<JWT signed by the MCP server>
```

| Field | Question that it answers |
|---|---|
| `subject_token` | For whom? Alice |
| `client_id`, `client_assertion` | Who asks? The MCP server |
| `audience` | For which receiver? Order Service |
| `scope` | For which rights? Read orders |

**Step 8.** The authorization server checks both proofs and its own rules. Then it issues Token B.

### Part 3: Order Service decides

```mermaid
sequenceDiagram
    participant A as Agent program
    participant M as MCP server
    participant O as Order Service
    M->>O: 9. GET /orders/42 + Token B
    O->>O: 10. check token, then owner
    O-->>M: 11. order 42
    M-->>A: 12. result, no token
```

*Which check protects other customers?* Step 10. Order Service compares the owner of order 42 with `sub` in Token B. No token exchange replaces this check.

## How does the MCP server prove its identity?

For the exchange, the MCP server is a confidential client. It is registered at the authorization server and has its own credential. This part is [machine-to-machine authentication](../../m2m-auth/index.md): one program proves its identity to another. Token A adds the user.

| Method | What the MCP server sends | When to use it |
|---|---|---|
| client secret | ID and secret | simple start; keep it in a secret store and rotate it |
| `private_key_jwt` | a short JWT signed with its private key | no shared secret at the authorization server |
| mutual TLS | a certificate with key proof | when a certificate infrastructure exists |
| [workload identity](../../m2m-auth/workload-identity/index.md) | a short-lived token from the platform, such as Kubernetes | no stored secret, if the authorization server supports it |

[Level 2, Step 2](levels/02-trace/index.md) shows a decoded client assertion.

*Why are two proofs needed?* Token A alone shows only that Alice is involved. A thief with Token A could otherwise trade it for tokens to other systems. The second proof ties the exchange to a known service, and the authorization server can limit what this service may request. RFC 8693 lets the authorization server decide whether it requires this proof. Always require it.

## What is token downscoping?

!!! note "Definition: Token downscoping"

    Token downscoping means that a service obtains a new token with fewer rights than the token or the grant that it already has.

| What gets smaller | Token A | Token B |
|---|---|---|
| receiver (`aud`) | `mcp-orders` | `order-service` |
| rights (`scope`) | `tools.orders` | `orders.read` |
| lifetime (`exp`) | 15 minutes | 2 minutes |

*Is every row a reduction?* No. The receiver **changes**; it does not shrink. Rights and lifetime are the actual downscoping. The names and times are examples.

```json title="Decoded payload: Token B (example)"
{"iss": "https://auth.shop.example", "sub": "alice",
 "aud": "order-service", "scope": "orders.read",
 "azp": "mcp-orders", "exp": 1800000120}
```

`azp` names the client that requested the token. The standard also defines `act`, a claim that names the acting party. Whether your token contains it depends on the product.

A scope such as `orders.read` says which **kind** of action is allowed. It does not say "only order 42". That limit comes from the owner check in Order Service. OAuth Rich Authorization Requests (RFC 9396) can describe finer rights, but needs support in your products.

!!! warning "An exchange does not reduce rights by itself"

    RFC 8693 does not require fewer rights. In Keycloak, `audience` limits the receivers, but `scope` can **add** optional scopes of the requesting client. Give the MCP server's client only the scopes that it needs. Then check a real Token B.

## Is a limited tool not enough?

A common objection: "The agent has only the tool `get_order`, and the ID token tells me the user. Why do I need another token?"

**The tool list limits the model. The token limits everybody who holds it.**

```mermaid
flowchart TD
    M[Model] --> T[Tool list:<br/>only get_order]
    T --> O[Order Service]
    X[Bug, leaked log or<br/>compromised MCP server] -->|calls directly<br/>with the token| O
    class X fail
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Why does the tool list not stop the lower path?* Whoever has the token sends HTTP requests directly. The tool list is never asked.

| Leaked token | What a thief can do as Alice |
|---|---|
| broad token for all shop APIs | read and cancel orders, change the address, see payments |
| Token B | read Alice's orders for a few minutes |

**Why not the ID token?**

| Question | ID token | Access token |
|---|---|---|
| Who is the user? | yes | yes, in `sub` |
| Who is the receiver? | the app that signed the user in | the API |
| What is allowed? | not stated | `scope` |

An API that accepts ID tokens accepts a token that was made for somebody else. It also cannot see which rights were granted.

## Do you need the exchange at all?

| Situation | Exchange? | Reason |
|---|---|---|
| the MCP server reads its own database | no | there is no next receiver; check Token A and the owner |
| the MCP server calls another API for a user | yes | the next API needs its own token |
| a job runs without a user | no | use [Client Credentials](levels/01-understand/index.md) |
| the external API has another authorization server, such as GitHub | usually not possible directly | the user connects the account; the MCP server keeps that separate token |
| the MCP server runs locally over stdio | not in this form | credentials come from the environment |

**Trade-off:** each exchange adds a network call and a dependency on the authorization server. Cache Token B until shortly before it expires, separately for each user, audience and scope. A cache without the user in its key could give Alice's token to Bob's request.

**When would you decide differently?** A service token plus a user ID in a header is simpler. Then Order Service must trust the MCP server completely, because a header proves nothing about Alice. Accept this only for a small internal system with low-risk data.

## Product differences

| Product | What to know |
|---|---|
| Keycloak | Standard token exchange is switched on per client. The client must be confidential, and its ID must be in the audience of Token A. |
| Microsoft Entra ID | It uses the On-Behalf-Of flow with the grant type `jwt-bearer` and `requested_token_use=on_behalf_of`. The incoming token goes into `assertion`. |

The MCP specification forbids an MCP server to accept tokens that were made for others, or to pass them on. It does not prescribe token exchange. Exchange is the usual way to follow this rule when user context must reach the next API.

## What can go wrong?

| Symptom | First check |
|---|---|
| `invalid_client` | the MCP server's own credential |
| `invalid_request` | Token A expired, or its audience does not contain the MCP server |
| `invalid_target` or `invalid_scope` | the client may not request this audience or scope |
| Order Service returns 401 | audience, issuer, signature and expiry of Token B |
| Order Service returns 403 | scope, or order 42 belongs to somebody else |

*What is the first step in each case?* Read the claims of the token in a safe environment. Never paste a real token into a public website or a log. Error codes can differ between products.

## Check your understanding

??? question "1. Who performs the token exchange: the model, the agent program or the MCP server?"

    The MCP server. It received Token A and needs a token for the next API. The model never sees any token.

??? question "2. An attacker steals Token A from a log. Why can he not trade it for Token B?"

    The exchange also needs the MCP server's own credential. He can still call the MCP server until Token A expires, so logs must not contain tokens.

??? question "3. Token B has scope orders.read and sub alice. Order 43 belongs to Bob. Who prevents access?"

    Order Service, with its owner check. The scope allows reading orders in general and does not name a specific order.

??? question "4. Your only tool is get_order. Which attack does a small token still limit?"

    Any use of the token outside the tool, for example after a leak or through a compromised MCP server.

??? question "5. An MCP server reads orders from its own database. Do you add a token exchange?"

    No. There is no next API. Check Token A and the owner of the order.

## Next steps

- [Lab concept](../../../../ai-engineering/agent-security/lab-concept.md): build this flow yourself with Keycloak on local Kubernetes.
- [Token validation, Trace](../../m2m-auth/access-token-validation/levels/02-trace/index.md): how an API checks a token.
- [Agent security, Build](../../../../ai-engineering/agent-security/levels/04-build/index.md): the policy that checks a tool call before Token A is used.
- [Identity contexts](../../index.md): user access, machine access and delegated access.

## Sources

Checked 2026-12-29. The requests and tokens are examples; the exchange was not run against a real authorization server.

- [RFC 8693, OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693), sections 2.1 and 4.1
- [MCP specification 2026-07-28, Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)
- [MCP, Security best practices: token passthrough and scope minimization](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices)
- [Keycloak, Token exchange](https://www.keycloak.org/securing-apps/token-exchange)
- [Microsoft identity platform, On-Behalf-Of flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow)
- [RFC 9396, Rich Authorization Requests](https://www.rfc-editor.org/rfc/rfc9396)
- [OpenID Connect Core, ID token](https://openid.net/specs/openid-connect-core-1_0.html)
