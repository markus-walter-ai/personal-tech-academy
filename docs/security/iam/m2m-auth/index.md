# Machine-to-Machine Authentication

A background service needs to read order 42 without a person signing in. The Order Service verifies the caller and its permissions. Machine-to-machine (M2M) authentication establishes the identity of the calling workload.

[Start Level 1 — Awareness](levels/01-awareness/index.md) for the basic flow. For practical experience, start the isolated [Python and FastAPI lab](levels/03-implementation/index.md).

## Learning depth

- [Level 1 — Awareness](levels/01-awareness/index.md): service identity, client credentials, certificates and AWS examples.
- [Level 2 — Understanding](levels/02-understanding/index.md): token taxonomy, validation, legacy mechanisms and anti-patterns. 45–60 min.
- [Level 3 — Implementation](levels/03-implementation/index.md): implement and test a protected API; optional Keycloak integration. 45–60 min for the local lab.
- Level 4 — Production (planned): incidents, credentials, caching, rotation, monitoring and outages.
- Level 5 — Expertise (planned): architecture decisions and cross-domain trust.

Related: [OAuth 2.0](../authorization/oauth2/index.md). The existing OAuth chapter is an optional introductory reference.

The catalogue covers common historical and modern enterprise mechanisms, not every proprietary token format. The local lab requires no AWS account.
