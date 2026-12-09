# Machine-to-Machine Authentication

A background service needs to read an order without a person signing in. The Order Service must verify which application sends the request and what that application may do. Machine-to-machine (M2M) authentication helps establish the identity of the calling application.

For example, a Billing Service can obtain an access token and use it to read order 42. A token with read permission does not give the service permission to delete the order.

[Start Level 1 — Awareness](levels/01-awareness/index.md) · 30–40 min including practice. No installation or AWS account required.

## Learning depth

- Level 1 — Awareness: service identity, OAuth client credentials, certificates, AWS mappings and common failures.
- Level 2 — Understanding (planned): token validation, trust relationships and key rotation.
- Level 3 — Implementation (planned): Python client, protected FastAPI endpoint and a real authorization server in an isolated lab.
- Level 4 — Production (planned): credentials, caching, outages, monitoring and incident diagnosis.
- Level 5 — Expertise (planned): architecture decisions and cross-domain trust.

Related: [OAuth 2.0](../authorization/oauth2/index.md). The existing OAuth chapter is an optional introductory reference, not a prerequisite.

Source: [RFC 6749, section 4.4](https://www.rfc-editor.org/rfc/rfc6749#section-4.4), October 2012, consulted 2026-12-09.
