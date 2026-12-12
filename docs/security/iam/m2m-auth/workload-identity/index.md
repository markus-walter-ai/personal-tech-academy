# Workload identity and federation

## What it is

Workload identity gives a running application or job a distinct identity. A trusted platform can issue temporary credentials to that workload instead of requiring a permanent secret in its configuration.

## Overview

A runtime identifies a workload, an issuer or credential service creates a short-lived credential, and a target verifies it under an explicit trust and permission policy. Federation means the target trusts an identity from another system under defined conditions. AWS roles and Kubernetes ServiceAccounts are examples.

Start with [Level 1](levels/01-understand/index.md) (10–15 min), then [Level 2](levels/02-trace/index.md) (20–30 min). Basic HTTP is enough to start. Levels 3–5 are not yet available for this topic. To compare with other approaches, use [M2M Authentication, Decide](../levels/03-decide/index.md).

## Small example (fictional)

A trusted runtime supplies Billing Service temporary credentials. Billing uses them to authenticate a read request to a compatible API. The target checks the assigned identity's read permission. The caller needs fresh credentials after expiry; no permanent API key is required in source code.

## Sources

[ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html); [AWS temporary security credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html); [API Gateway IAM authorization](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html); [Kubernetes ServiceAccounts for Pods](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/). Consulted for service behavior, not a deployed system. Consulted 2026-12-09.
