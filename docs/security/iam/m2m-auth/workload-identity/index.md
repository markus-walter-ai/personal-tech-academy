# Workload identity and federation

## What it is

Workload identity means that the platform running a program gives it an identity and temporary credentials, so the program stores no permanent key. Federation extends this across systems, for example when AWS trusts a GitHub Actions job. Examples are ECS task roles, Kubernetes service accounts and CI OIDC tokens. This is a technology topic within [M2M Authentication](../index.md).

!!! tip "Key idea"

    The platform vouches for the program at runtime; a trust policy says who gets the identity, a permission policy what it may do.

## Overview

| Level | Guiding question | Time |
|---|---|---|
| [1 Understand](levels/01-understand/index.md) | How does a platform supply identity, and what is federation? | 15 min |
| [2 Trace](levels/02-trace/index.md) | How do trust and permission policies, SigV4 and Kubernetes federation work? | 30 min |

*Which levels exist?* Understand and Trace. To compare workload identity with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Quick reference

| Platform | Identity | Typical target |
|---|---|---|
| Amazon ECS | task role | AWS APIs, API Gateway with IAM |
| Kubernetes | projected service account token | cluster API, cloud via federation |
| GitHub Actions | OIDC token | cloud roles via federation |

| Symptom | First check |
|---|---|
| no credentials | role assignment, trust policy |
| 403 with fresh credentials | permission policy, explicit deny |
| exchange denied | issuer, subject, audience |

## Sources

Checked 2026-12-12. [ECS task roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html), [AWS temporary credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html), [Kubernetes service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/), [GitHub Actions OIDC with AWS](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services).
