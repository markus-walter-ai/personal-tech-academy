# Interview solution

A strong answer walks through the five questions:

1. Check what each receiver accepts; vendor and cloud APIs often decide for you.
2. Prefer platform identity (ECS task roles, Kubernetes service accounts, CI OIDC federation) so that no long-lived secret is stored.
3. For many callers and APIs, use OAuth Client Credentials with one central issuer and scopes per caller.
4. For high-value calls, require proof of a private key: mutual TLS, often through a service mesh, or DPoP.
5. Weigh operating effort (issuer, certificate authority, rotation, monitoring) and prefer managed services. Record the decision as an ADR with consequences.

Mention that every option only proves identity; authorization stays a separate check.
