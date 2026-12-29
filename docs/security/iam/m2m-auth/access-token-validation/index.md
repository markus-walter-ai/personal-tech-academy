# Access token validation: JWT and opaque tokens

## What it is

Access token validation is how a protected API decides whether to trust a token. It checks who issued the token, for which API, until when and with which rights. Tokens can be JWTs, which the API verifies itself, or opaque strings, which it checks with the issuer. This is a technology topic within [M2M Authentication](../index.md); [OAuth 2.0](../../authorization/oauth2/index.md) explains how tokens are issued.

!!! tip "Key idea"

    The API checks the signature first, then issuer, audience, expiry and type, and the scope last.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | What do JWT, opaque and bearer mean, and who checks? | 15 min |
| [2 Trace](levels/02-trace/index.md) | Which claims, in which order, and what about rotation and copies? | 30 min |
| [4 Build](levels/04-build/index.md) | How do I implement the checks in Python, up to a real issuer? | 50 min |
| [5 Operate](levels/05-operate/index.md) | How do I rotate, survive outages and diagnose 401 waves? | 40 min |

**In depth:** [JWT signature verification and its RFCs](signature-verification.md) shows how the signature check works, what it does not prove, and which RFC to read (15 min).

*Which levels exist?* Understand and Trace for everyone; Build and Operate for the hands-on path. To compare tokens with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Quick reference

**Check order:** allowed algorithm and signature (key from the JWKS by `kid`), `iss`, `aud`, `exp` (small leeway), token type, scope, business rule.

| Term | Answers |
|---|---|
| access token | purpose: grants API access |
| JWT or opaque | format: readable claims or a random string |
| bearer or sender-constrained | presentation: possession is enough, or key proof needed |

| Status | Typical cause |
|---|---|
| 401 | bad signature, wrong issuer or audience, expired, wrong type |
| 403 | valid token, scope or business permission missing |

## Sources

Checked 2026-12-12. [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519), [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725), [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068), [RFC 7662](https://www.rfc-editor.org/rfc/rfc7662), [RFC 9449](https://www.rfc-editor.org/rfc/rfc9449).
