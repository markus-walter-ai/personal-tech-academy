# OAuth 2.0

## What it is

OAuth 2.0 is a framework that lets an application get limited access to a protected API. The application gets a short-lived access token from an authorization server and shows it to the API, instead of sending its long-term credential everywhere. For machine-to-machine access, the Client Credentials grant matters most. This is a technology topic used by [M2M Authentication](../../m2m-auth/index.md).

!!! tip "Key idea"

    OAuth separates getting access, from a trusted server, from using access, at the API.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | Which roles and requests make up OAuth, and is it a login? | 15 min |
| [2 Trace](levels/02-trace/index.md) | What exactly is sent, how does the client prove itself, what about users? | 40 min |

**In depth:** [Token exchange and downscoping](token-exchange.md) follows one agent request through an MCP server to an API, with every token (20 min).

*Which levels exist?* Understand and Trace. The API side and the hands-on part live in [Token validation](../../m2m-auth/access-token-validation/index.md) (Build and Operate). To compare OAuth with other approaches, use [M2M Authentication, Decide](../../m2m-auth/levels/03-decide/index.md).

## Quick reference

| Case | Grant |
|---|---|
| job or service acting for itself | Client Credentials |
| app acting for a user | Authorization Code with PKCE (plus OIDC for login) |
| service acting for a user at another API | [token exchange](token-exchange.md), if supported |
| password or implicit grant | do not use |

| Credential | Goes to |
|---|---|
| client secret or client assertion | authorization server |
| access token | resource server (API) |
| ID token | the client app only |

## Sources

Checked 2026-12-12. [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749), [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750), [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693), [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700), [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html).
