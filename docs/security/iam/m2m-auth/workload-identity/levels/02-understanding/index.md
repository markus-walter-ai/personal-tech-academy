# Workload identity and federation — Understanding

## What it is

Workload identity gives a running application or job a distinct identity. A trusted platform can issue temporary credentials to that workload instead of requiring a permanent secret in its configuration.

## Overview

A runtime identifies a workload, an issuer or credential service creates a short-lived credential, and a target verifies it under an explicit trust and permission policy. Federation means the target trusts an identity from another system under defined conditions. AWS roles and Kubernetes ServiceAccounts are examples.

**Goal:** Trace AWS IAM role credentials and request signing, Kubernetes projected tokens and federated trust boundaries. **Time:** 20–30 min. Level 1 is recommended. No installation; conceptual examples only.

## Worked example: separate the trust rule from the permission rule

Billing Service is a fictional application. It runs on a platform and needs read-only access to Order Service. The platform knows which task it starts. A trust rule permits that task to receive a role; a permission rule grants only GET access.

!!! note "Definition: Trust and permission policies"

    A trust policy describes who may use an identity or assume a role. A permission policy describes what that identity may do.

The runtime supplies temporary credentials. The caller does not need to store a permanent shared key. The receiver verifies the credential and checks the requested operation. It denies a request for deletion.

### AWS example: ECS, IAM and SigV4

The task role grants application code its AWS permissions. An ECS role trust policy permits the ECS tasks service (ecs-tasks.amazonaws.com) to assume the role, subject to configured conditions. The task definition associates the role with the task. Limit who may assign or pass the role, and grant only the needed execute-api:Invoke action on the read route. The task execution role is different: ECS uses it for activities such as pulling container images. Do not give the application the execution role's duties.

AWS Security Token Service (STS) issues temporary AWS credentials. They consist of an access key ID, secret access key, session token and expiry. The secret access key remains confidential. The software development kit (SDK) obtains the task-role credentials from its supported credential provider and renews them as required. The application signs the API request using a supported SigV4 signer.

```mermaid
sequenceDiagram
    participant E as ECS credential provider
    participant B as Billing Service
    participant G as API Gateway IAM
    participant O as Order Service
    B->>E: Obtain task credentials
    E-->>B: Temporary key, session token, expiry
    B->>G: SigV4-signed GET /orders/42
    G->>G: Verify signature and invoke permission
    G->>O: Forward permitted GET
    O-->>G: Order 42
    G-->>B: 200
```

*The session token is one part of signing credentials, not an OAuth bearer token.* A SigV4 request authenticates to an AWS-compatible endpoint. API Gateway invokes an IAM-protected HTTP route only if the caller has the required execute-api permission. The role does not make an arbitrary third-party API understand AWS credentials.

Consider an illustrative credential expiring at 12:05. At 12:04 a correctly signed request may pass. After expiry, the credential is no longer usable. The provider should obtain fresh credentials. An explicit deny or missing route permission still prevents access even with fresh credentials.

## Kubernetes and federation

!!! note "Definition: ServiceAccount"

    A Kubernetes ServiceAccount represents a workload identity within a cluster. A Pod can use a projected, time-limited ServiceAccount token.

A Pod is the unit in which Kubernetes runs one or more containers. Its projected token can have a specific audience (the expected receiver). The receiving system verifies the issuer, signature, audience and other required claims. The receiver can then map the identity to a permission policy or exchange it for its own credentials if the trust relationship permits it.

```mermaid
flowchart TD
    K[Kubernetes token issuer] -->|Token for configured audience| B[Billing Pod]
    B -->|Federated identity proof| F[Trusted credential service]
    F -->|Temporary target credentials| B
    B -->|Authenticated read request| O[Target API]
```

*The exchange is a separate step, not an automatic property of ServiceAccounts.* A token issued for the Kubernetes API is not automatically suitable for a cloud provider or Order Service. The receiver must explicitly trust the issuer and restrict which workload can obtain which identity. CI jobs can use the same federation idea with OpenID Connect identity tokens; configure the trust conditions to restrict repository, job or deployment context.

## Compare and diagnose

| Issue | First check |
| --- | --- |
| No task credentials | Runtime identity assignment and credential provider |
| Fresh AWS credential cannot call API | Role policy, target route, signature and explicit deny |
| Expired credential | Refresh, time and SDK configuration |
| Federated exchange denied | Expected issuer, subject, audience and trust conditions |
| All workloads share one role | Separate roles according to their required actions |

Do not copy a temporary key into a source file to fix a runtime credential error. Use the supported provider and inspect nonsecret identity and permission information. Avoid broad trust rules and prevent workloads from obtaining the credentials of other workloads.

## When to choose this approach

It is a strong option for supported cloud services or trusted container environments. OAuth remains useful across APIs that do not support the platform's credential system. mTLS can complement either. Workload identity describes credential sourcing and identity lifecycle, not a single request protocol.

## Check your understanding

Is an AWS STS session token an OAuth bearer access token?

??? question "Show the answer"

    No. It accompanies the temporary AWS access key and secret used for request signing.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Return to the [M2M technology map](../../../index.md). No independent implementation lab is claimed for this topic.

## Sources

[ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html); [AWS temporary security credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html); [API Gateway IAM authorization](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html); [Kubernetes ServiceAccounts for Pods](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/). Consulted for service behavior, not a deployed system. Consulted 2026-12-09. Examples are conceptual, not deployed.
