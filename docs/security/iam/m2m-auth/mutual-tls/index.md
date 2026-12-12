# Mutual TLS and certificates

## What it is

Mutual TLS (mTLS) is TLS in which both client and server prove their identity with a certificate and a private key. No password or token travels over the network, and a copied certificate is useless without its key. Service meshes use it to give every service an identity. This is a technology topic within [M2M Authentication](../index.md).

!!! tip "Key idea"

    In mutual TLS both sides prove they own a private key, and the server still decides what the client may do.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How do certificates and mutual TLS prove identity? | 15 min |
| [2 Trace](levels/02-trace/index.md) | What happens in the handshake, what is validated, and how does it combine with OAuth? | 30 min |

*Which levels exist?* Understand and Trace. To compare mTLS with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Quick reference

| Check | Fails when |
|---|---|
| chain | issuer missing or not trusted |
| validity | certificate expired or not yet valid |
| key usage | not meant for client or server use |
| name or identity | does not match the receiver's rules |

| Result | Meaning |
|---|---|
| handshake fails | certificate not trusted or invalid |
| connected, 403 | trusted identity, no permission |

**Rules:** one key and certificate per service, never disable verification, renew before expiry, map identities to explicit permissions.

## Sources

Checked 2026-12-12. [RFC 9846 TLS 1.3](https://www.rfc-editor.org/info/rfc9846/), [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280), [RFC 8705](https://www.rfc-editor.org/rfc/rfc8705).
