# OAuth 2.0

## What it is

OAuth 2.0 is a framework for granting limited access to protected resources. A client obtains an access token rather than presenting its long-term credential to every API.

## Overview

The client requests access. An authorization server grants access under policy. The resource server protects the data and validates the token. OAuth supports access on behalf of a user and access on behalf of the application itself.

For machine-to-machine access, focus on the Client Credentials grant. For user login, OpenID Connect adds identity features to OAuth.

Start with [Level 1](levels/01-understand/index.md) (10–15 min), then [Level 2](levels/02-trace/index.md) (35–45 min, including optional delegation detail). To compare OAuth with other service-authentication mechanisms, use [M2M Authentication, Decide](../../m2m-auth/levels/03-decide/index.md). The hands-on part lives in [Token validation, Build](../../m2m-auth/access-token-validation/levels/04-build/index.md); its optional Keycloak unit demonstrates a real token request. Independent OAuth levels 3–5 are not yet available.

## Small example (fictional)

Billing Service authenticates at the authorization server. It requests read access and receives an access token. It sends that token, not its original client credentials, to Order Service. The API validates the token and enforces read permission.

## Sources

[RFC 6749: OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749), sections 2–5 (2012); [RFC 6750: Bearer tokens](https://www.rfc-editor.org/rfc/rfc6750); [RFC 9700: Security BCP](https://www.rfc-editor.org/rfc/rfc9700) (2025); [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html); [RFC 7523: JWT client assertions](https://www.rfc-editor.org/rfc/rfc7523), as updated by [RFC 10070](https://www.rfc-editor.org/info/rfc10070/) (November 2026); [Cognito resource servers and M2M](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-define-resource-servers.html); [API Gateway JWT authorizers](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html). Consulted 2026-12-09.
