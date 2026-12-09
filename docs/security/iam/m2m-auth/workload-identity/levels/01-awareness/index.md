# Workload identity and federation — Awareness

## What it is

Workload identity gives a running application or job a distinct identity. A trusted platform can issue temporary credentials to that workload instead of requiring a permanent secret in its configuration.

## Overview

A runtime identifies a workload, an issuer or credential service creates a short-lived credential, and a target verifies it under an explicit trust and permission policy. Federation means the target trusts an identity from another system under defined conditions. AWS roles and Kubernetes ServiceAccounts are examples.

**Goal:** Identify the workload, credential issuer and target and distinguish temporary credentials from permanent keys. **Time:** 10–15 min. Basic HTTP; no installation.

## Worked example: credentials supplied at runtime

Billing Service is a fictional job running on a trusted platform. It needs to read order 42. The platform identifies the job and grants it temporary credentials for a receiving API that supports that credential system.

!!! note "Definition: Workload"

    A workload is a running application, job or service. Its identity should be separate from a person's account.

The job obtains credentials through the supported runtime interface. It uses them to authenticate the API request. The receiver verifies the credential and read permission.

```mermaid
flowchart TD
    P[Trusted platform] -->|Temporary credentials| B[Billing Service]
    B -->|Authenticated GET order 42| O[Order Service]
    O -->|200 if authorized| B
```

*The credential is issued for the workload, not embedded in source code.* If the job loses permission or the temporary credential expires, access may fail. Renew credentials through the platform; do not create a permanent fallback key.

### Optional AWS mapping

Amazon Elastic Container Service (ECS) runs applications in containers. An AWS Identity and Access Management (IAM) task role supplies temporary credentials to the application. AWS Signature Version 4 (SigV4) uses these credentials to sign a request. API Gateway with IAM authorization checks the signature and the execute-api permission for the GET route. Order Service still checks business permissions. This works only if the target supports AWS authorization.

## Limits

The runtime must be trusted, and its identity assignment must be controlled. Temporary credentials can still be stolen and reused until expiry or another effective restriction. Workload identity is not a replacement for least privilege.

## Check your understanding

Does platform identity remove all need for permissions?

??? question "Show the answer"

    No. The target still checks what the assigned identity may do.

## Practice and next step

[Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml). Continue to [Level 2](../02-understanding/index.md).

## Sources

[ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html); [AWS temporary security credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html); [API Gateway IAM authorization](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html); [Kubernetes ServiceAccounts for Pods](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/). Consulted for service behavior, not a deployed system. Consulted 2026-12-09. Examples are conceptual, not deployed.
