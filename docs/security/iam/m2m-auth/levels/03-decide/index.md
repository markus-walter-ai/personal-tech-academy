# Machine-to-Machine Authentication: Decide

## What you will decide

Your services must call each other, and you must choose how they prove their identity. The options are API keys, OAuth tokens, mutual TLS and platform identity. None is best everywhere. This level first compares what each one really checks. Then five questions lead you to a justified choice, which you write down as a short architecture decision record.

!!! tip "Key idea"

    Choose the approach that the receiver supports, that stores the fewest long-lived secrets and that your team can operate.

## Overview

First compare the approaches. Then ask five questions in a fixed order: hard constraints first, preferences last.

```mermaid
flowchart TD
    C[Compare the<br/>approaches] --> Q1[1. Receiver<br/>accepts?]
    Q1 --> Q2[2. Platform<br/>identity?]
    Q2 --> Q3[3. How many<br/>callers?]
    Q3 --> Q4[4. Copied<br/>credential risk?]
    Q4 --> Q5[5. Team can<br/>operate?]
```

*In which order do you decide?* Compare first, then answer the questions from the hardest constraint to the softest.

**Your path through this lesson** (40 minutes, no installation needed)

1. What does each approach check? (8 min)
2. What does the receiver accept? (5 min)
3. Can the platform supply the identity? (7 min)
4. How many callers and APIs are there? (6 min)
5. How bad is a copied credential? (7 min)
6. What can your team operate? (7 min)

**Before this level** read [Level 1](../01-understand/index.md) and Level 2 of each technology:

- [Shared secrets](../../shared-secrets/levels/02-trace/index.md)
- [OAuth 2.0](../../../authorization/oauth2/levels/02-trace/index.md) and [Token validation](../../access-token-validation/levels/02-trace/index.md)
- [Mutual TLS](../../mutual-tls/levels/02-trace/index.md)
- [Workload identity](../../workload-identity/levels/02-trace/index.md)

**Example used in this lesson:** a fictional online shop with six services on Amazon ECS and one external partner.

## Step 1: What does each approach check?

!!! tip "Key idea"

    All four approaches prove who is calling, but differ in what a thief can reuse.

Take one request: Billing Service reads order 42 from Order Service. Here is the same request with each approach.

| Approach | Billing Service presents | Order Service checks | A copy is usable? |
|---|---|---|---|
| API key | `X-API-Key: billing-k1.…` | key ID and verifier | yes, until disabled |
| OAuth token | `Authorization: Bearer eyJ…` | signature, `iss`, `aud`, `exp`, scope | yes, until `exp` |
| Mutual TLS | client certificate in the handshake | certificate chain and private key proof | no, needs the private key |
| Platform identity | request signed with temporary credentials | signature and IAM policy | only until the credentials expire |

*What does each approach check, and what can a thief reuse?* The first two send a reusable secret. The last two prove something a copy cannot easily repeat.

None of them answers *what* Billing Service may do. Every approach still needs an authorization check.

!!! abstract "Deep dive: each mechanism step by step"

    The Level 2 pages listed above trace each approach with real data. This page only compares them.

??? question "Quick check: Which two approaches send a secret that works for anyone who copies it?"

    API keys and bearer tokens. A copied mTLS certificate is useless without its private key.

## Step 2: What does the receiver accept?

!!! tip "Key idea"

    The receiving system sets the hard limit: you can only choose among the methods it accepts.

You rarely control both sides. A vendor API may accept only API keys. AWS service APIs require signed requests. An old Windows service may require Kerberos.

| Receiver | Accepts | Your choice |
|---|---|---|
| your own new API | anything you build | open, continue with Step 3 |
| SaaS vendor API | API key only | API key, protected well |
| AWS service, for example S3 | AWS signature (SigV4) | platform identity on AWS |
| legacy Windows service | Kerberos | Kerberos, plan a migration |

*How much freedom do you have?* Only for your own APIs. For others, the receiver decides.

!!! warning "Do not add a weaker side door"

    If the receiver supports a strong method, do not add an API key "just for this one job". Every extra method is an extra attack path.

??? question "Quick check: A payment provider accepts only API keys. Is OAuth an option?"

    No. Use an API key with the narrowest rights, store it in a secret manager and rotate it.

## Step 3: Can the platform supply the identity?

!!! tip "Key idea"

    If the runtime can vouch for the caller, prefer platform identity, because no long-lived secret must be stored.

Every stored secret can leak. Platforms such as AWS, Kubernetes or GitHub Actions can give a workload temporary credentials instead.

!!! note "Definition: Workload identity"

    Workload identity is an identity that the platform assigns to a running program. **Example:** an ECS task role, a Kubernetes service account, a GitHub Actions OIDC token.

| Caller runs on | Platform identity | Works directly with |
|---|---|---|
| Amazon ECS | task role | AWS APIs, API Gateway with IAM |
| Kubernetes | service account token | cluster APIs, cloud federation |
| GitHub Actions | OIDC token | cloud roles via federation |
| laptop or plain VM | none | continue with Step 4 |

*Where is platform identity available?* Wherever a platform runs your code and you can map its identity to permissions.

??? question "Quick check: A nightly job on ECS calls an S3 bucket. Which approach and why?"

    The ECS task role. It supplies temporary credentials, so the job stores no access key.

## Step 4: How many callers and APIs are there?

!!! tip "Key idea"

    One caller and one API can live with a key, but many of each need a central authorization server.

With keys, every API must know every caller's key. With 6 services that call each other, this can mean up to 30 keys to store and rotate. A central authorization server reduces this to one secret per caller.

!!! note "Definition: Central issuance"

    Central issuance means one authorization server issues all tokens. APIs trust that one issuer instead of many keys.

| Setup | Credentials to manage | Fits |
|---|---|---|
| 1 caller, 1 API | 1 key | API key |
| 6 services, all call each other | up to 30 keys, or 6 client secrets | OAuth Client Credentials |
| external partners with different rights | one client per partner, with scopes | OAuth Client Credentials |

*When does a key setup break down?* When callers and APIs multiply, and when rights must differ per caller.

??? question "Quick check: Why does central issuance make offboarding a partner easier?"

    You disable one client at the authorization server. No API must change its stored keys.

## Step 5: How bad is a copied credential?

!!! tip "Key idea"

    When a stolen credential would cause serious damage, require proof of a private key instead of a bearer credential.

API keys and bearer tokens share one weakness: a copy works like the original. For a product catalog this may be fine. For moving money it is not.

| Damage if copied | Approach |
|---|---|
| low: public or harmless data | API key or bearer token |
| medium: internal business data | short-lived bearer tokens with narrow scopes |
| high: payments, admin actions, personal data | mutual TLS or sender-constrained tokens (DPoP) |

*How much protection is enough?* Match it to the damage a stolen credential could cause.

Mutual TLS also fits when all services already run in a service mesh. The mesh then issues and rotates certificates automatically.

??? question "Quick check: An admin API can delete customer accounts. Is a 5-minute bearer token enough?"

    Probably not. A copy works for 5 minutes. Use mutual TLS or sender-constrained tokens, plus narrow scopes.

## Step 6: What can your team operate?

!!! tip "Key idea"

    Every approach needs ongoing work, so choose the one whose rotation, monitoring and failures your team can handle.

The safest design fails if nobody can run it.

| Approach | Ongoing work | Typical failure |
|---|---|---|
| API key | rotate keys, find leaks | forgotten or leaked key |
| OAuth | run or buy an issuer, rotate signing keys | issuer outage, clock drift |
| Mutual TLS | run a certificate authority, renew certificates | expired certificate |
| Platform identity | maintain trust and permission policies | too broad permissions |

*Which work comes with which option?* Managed services, for example Amazon Cognito or a service mesh, take much of it away.

Some rules apply to every approach. Examples: 401 versus 403, no credentials in logs, reject on failed checks, rotate with overlap.

!!! abstract "Deep dive: operations across all approaches"

    The unit [Operations across mechanisms](units/operations-across-mechanisms.md) collects these shared rules. The technology pages, for example [Token validation, Operate](../../access-token-validation/levels/05-operate/index.md), go into detail.

??? question "Quick check: A team of two has no certificate know-how. Is a self-run certificate authority a good idea?"

    Usually not. Prefer a managed option, or OAuth with a managed authorization server.

## Putting it together

The questions form a decision guide:

```mermaid
flowchart TD
    A{Receiver fixed?} -->|yes| B[Use what it accepts]
    A -->|no| C{Platform identity?}
    C -->|yes| D[Platform identity]
    C -->|no| E{High damage if copied?}
    E -->|yes| F[mTLS or DPoP]
    E -->|no| G[OAuth Client Credentials]
    class B,D,F,G ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Which approach fits?* Follow the questions. Then check Step 4 and Step 6 for scale and team effort.

Real systems often **combine** approaches:

| Combination | Why |
|---|---|
| platform identity to get an OAuth token | no stored client secret |
| mTLS-bound OAuth tokens | central rights, and a copy is useless |
| API key at the edge, tokens inside | partners keep it simple, services stay strict |

*Which combinations are common?* Each one covers a weakness of the other part.

**Example ADR: service-to-service authentication in the online shop**

| Part | Content |
|---|---|
| Context | Six services run on Amazon ECS behind API Gateway. One external partner reads orders. A team of four runs the platform. |
| Options | API keys, OAuth Client Credentials, mutual TLS, ECS task roles with IAM authorization |
| Decision | Internal calls use ECS task roles and API Gateway IAM authorization. The partner uses OAuth Client Credentials from Amazon Cognito with the scope `orders.read`. |
| Consequences | No stored secrets inside the platform. IAM policies need reviews. The partner secret is rotated yearly. mTLS is postponed until payment services arrive. |

**You can now:**

- compare what each approach checks and what a copy can do
- name the five decision questions in order
- choose an approach or a combination for a scenario
- write a short ADR with context, options, decision and consequences

## Check your understanding

??? question "1. A startup has one backend and one partner API that accepts only API keys. What do you choose?"

    An API key, because the receiver decides. Give it the narrowest rights, store it in a secret manager and plan rotation.

??? question "2. Twenty internal services on Kubernetes call each other. Which approach, and why not API keys?"

    Platform identity or OAuth with central issuance, possibly mTLS through a service mesh. API keys would mean hundreds of keys to store and rotate.

??? question "3. A GitHub Actions pipeline deploys to AWS with an access key stored as a secret. What would you change?"

    Use GitHub's OIDC token with an AWS role (federation). The pipeline then gets temporary credentials and stores no key.

??? question "4. Spot the mistake: 'We use mutual TLS, so every service with a valid certificate may call every endpoint.'"

    mTLS only proves identity. Each service still needs an authorization check for what the caller may do.

??? question "5. A payment service must accept requests only from the order service. A copied credential must not work. What do you choose?"

    Mutual TLS or sender-constrained tokens, plus a permission check that allows only the order service.

??? question "6. Why is 'platform identity to get an OAuth token' a useful combination?"

    The caller needs no stored client secret, and the APIs still get central, scoped tokens.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Hands-on: [Shared secrets, Build](../../shared-secrets/levels/04-build/index.md) · [Token validation, Build](../../access-token-validation/levels/04-build/index.md) and [Operate](../../access-token-validation/levels/05-operate/index.md)
- Shared rules: [Operations across mechanisms](units/operations-across-mechanisms.md)
- Lookup: [authentication catalogue](../../catalogue.md) with older and special methods

## Sources

Checked 2026-12-12. Standards and official documentation; the ADR is a fictional example.

- [RFC 9700, OAuth 2.0 security best current practice](https://www.rfc-editor.org/rfc/rfc9700)
- [RFC 8705, Mutual TLS for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8705) and [RFC 9449, DPoP](https://www.rfc-editor.org/rfc/rfc9449)
- [AWS Signature Version 4](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv.html)
- [Amazon ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)
- [API Gateway IAM authorization](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html)
- [Configuring OpenID Connect in Amazon Web Services (GitHub Actions)](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services)
- [Kubernetes service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)
- [Michael Nygard, Documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
