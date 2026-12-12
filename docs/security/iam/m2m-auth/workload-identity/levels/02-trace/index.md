# Workload identity: Trace

## What it is

Level 1 showed that the platform supplies temporary credentials. This level traces how. You see the two policies behind every workload identity and follow an ECS task from credentials to a signed request. Then you trace Kubernetes federation and diagnose typical failures.

!!! tip "Key idea"

    A trust policy decides who may receive an identity, and a permission policy decides what that identity may do.

## Overview

```mermaid
flowchart TD
    W[Workload] --> T{Trust policy:<br/>may it get the role?}
    T -->|yes| C[Temporary credentials]
    C --> P{Permission policy:<br/>may it do this?}
    P -->|yes| OK[Request allowed]
    T -.->|no| X[No credentials]
    P -.->|no| F[403]
    class OK ok
    class X,F fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Which two gates does a workload pass?* First the trust policy, which hands out credentials, then the permission policy, which allows the action.

**Your path through this lesson** (30 minutes, no installation needed)

1. What do the two policies decide? (5 min)
2. How does an ECS task get and use credentials? (8 min)
3. What is the difference between task role and execution role? (4 min)
4. How does Kubernetes federation work? (7 min)
5. How do you diagnose failures? (6 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** Billing Service runs on Amazon ECS. It reads order 42 through API Gateway with IAM authorization.

## Step 1: What do the two policies decide?

!!! tip "Key idea"

    Trust and permission are separate rules, and both must allow the request.

!!! note "Definition: Trust policy"

    A trust policy says who may use an identity or assume a role. **Example:** "ECS tasks may assume the role billing-task".

!!! note "Definition: Permission policy"

    A permission policy says what an identity may do. **Example:** "billing-task may call GET /orders/*".

Trust policy of the role `billing-task`:

```json title="AWS IAM trust policy of the role billing-task"
{"Effect": "Allow", "Principal": {"Service": "ecs-tasks.amazonaws.com"},
 "Action": "sts:AssumeRole"}
```

Permission policy of the same role:

```json title="AWS IAM permission policy of the role billing-task"
{"Effect": "Allow", "Action": "execute-api:Invoke",
 "Resource": "arn:aws:execute-api:eu-central-1:123456789012:abc123/*/GET/orders/*"}
```

| Policy | Question | Too broad means |
|---|---|---|
| trust | who may get the role? | other workloads can become Billing |
| permission | what may the role do? | Billing can do more than read |

*What goes wrong if a policy is too broad?* A loose trust policy lets others take the identity; a loose permission policy gives it too much power.

??? question "Quick check: The permission policy allows only GET. Billing sends DELETE. Result?"

    403. The identity is valid, but the permission policy does not allow the action.

## Step 2: How does an ECS task get and use credentials?

!!! tip "Key idea"

    The SDK fetches credentials from ECS and signs each request; the gateway checks signature and policy.

!!! note "Definition: Request signing (SigV4)"

    AWS Signature Version 4 is a way to sign an HTTP request with temporary credentials. The secret key never travels; only the signature does.

```mermaid
sequenceDiagram
    participant E as ECS credentials
    participant B as Billing Service
    participant G as API Gateway
    participant O as Order Service
    B->>E: 1. get task credentials
    E-->>B: 2. key ID, secret, session token, expiry
    B->>G: 3. SigV4-signed GET /orders/42
    G->>O: 4. forward after signature and policy check
    O-->>B: 5. 200 (via gateway)
```

*Who checks what?* API Gateway verifies the signature and the invoke permission; Order Service checks business rules.

The signed request carries the signature, not the secret. Computed for this lesson with example credentials:

```http title="HTTP request: signed with temporary AWS credentials"
GET /prod/orders/42 HTTP/1.1
Host: abc123.execute-api.eu-central-1.amazonaws.com
X-Amz-Date: 20261212T143000Z
X-Amz-Security-Token: EXAMPLESESSIONTOKEN
Authorization: AWS4-HMAC-SHA256 Credential=ASIAEXAMPLEKEYID/20261212/eu-central-1/execute-api/aws4_request, SignedHeaders=host;x-amz-date;x-amz-security-token, Signature=ac1c93db72c7f3fce1863d0c73d4e96cd564e001162bc255b02ff60289df392f
```

The temporary credentials have four parts: access key ID, secret access key, session token and expiry. The session token is not an OAuth bearer token. It only works together with a valid signature.

??? question "Quick check: Is an AWS STS session token an OAuth bearer access token?"

    No. It accompanies the temporary access key and secret, which are used for request signing.

## Step 3: What is the difference between task role and execution role?

!!! tip "Key idea"

    The task role is for your application code; the execution role is for ECS itself.

| Role | Used by | For |
|---|---|---|
| task role | your application | calling AWS APIs and IAM-protected routes |
| task execution role | the ECS agent | pulling images, writing logs, reading startup secrets |

*Who uses which role?* Your code never needs the execution role's rights.

Both roles appear in the task definition:

```json title="ECS task definition: task role and execution role (excerpt)"
{"family": "billing",
 "taskRoleArn": "arn:aws:iam::123456789012:role/billing-task",
 "executionRoleArn": "arn:aws:iam::123456789012:role/billing-execution",
 "containerDefinitions": [{"name": "billing", "image": "billing:1.4"}]}
```

!!! warning "Do not merge the roles"

    Giving the application the execution role's rights, or the other way round, widens what a compromised container can do.

??? question "Quick check: Billing Service cannot call API Gateway, but its image starts fine. Which role do you check?"

    The task role. Image pulling uses the execution role, which works.

## Step 4: How does Kubernetes federation work?

!!! tip "Key idea"

    A Pod trades a short-lived audience-bound token for target credentials at a service that trusts the cluster.

!!! note "Definition: Projected service account token"

    A projected service account token is a short-lived token that Kubernetes puts into a Pod. It names the Pod's service account and an audience.

```mermaid
sequenceDiagram
    participant K as Kubernetes
    participant B as Billing Pod
    participant F as Credential service
    participant T as Target API
    K-->>B: 1. token, aud: credential service
    B->>F: 2. exchange token
    Note over F: issuer, subject, audience trusted?
    F-->>B: 3. temporary target credentials
    B->>T: 4. authenticated request
```

*Where is trust decided?* At the credential service, which checks issuer, subject and audience before it issues anything.

The Pod asks for the token in its specification:

```yaml title="YAML: Pod with a projected service account token"
volumes:
  - name: cloud-token
    projected:
      sources:
        - serviceAccountToken:
            audience: sts.amazonaws.com
            expirationSeconds: 3600
            path: token
```

Kubernetes writes the token to the file `token` and renews it before it expires.

A token for the Kubernetes API is not automatically valid elsewhere. The credential service must trust the cluster's issuer and restrict which service account gets which identity. CI systems use the same pattern with OIDC tokens.

??? question "Quick check: Trace the exchange of a Pod's projected token."

    The Pod presents its token to an explicitly trusted exchange service. Issuer, subject and audience must match, and target credentials are issued only under policy.

## Step 5: How do you diagnose failures?

!!! tip "Key idea"

    Find out whether the workload got no credentials, expired credentials or credentials without the right permission.

Assume Billing's credentials expire at 12:05. At 12:04 a signed request passes. After 12:05 the old credentials fail, and the SDK must already hold fresh ones.

| Symptom | First check |
|---|---|
| no credentials at all | role assignment, trust policy, credential provider |
| fresh credentials, still 403 | permission policy, route, explicit deny |
| fails right after expiry | SDK renewal, clock, configuration |
| federated exchange denied | expected issuer, subject, audience, trust conditions |
| all workloads share one role | split roles by needed actions |

*Which symptom points where?* Missing credentials point to trust; 403 points to permission.

??? question "Quick check: An explicit deny exists for the route. Do fresh credentials help?"

    No. An explicit deny always wins over an allow.

## Putting it together

```mermaid
flowchart TD
    A[Assign role to task] --> T[Trust policy allows ECS]
    T --> C[SDK gets credentials]
    C --> S[SigV4-signed request]
    S --> P{Permission policy}
    P -->|allow| OK[200]
    P -->|deny| X[403]
    class OK ok
    class X fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*What has to be right end to end?* Role assignment, trust policy, credential renewal, signature and permission policy.

**You can now:**

- separate trust policy from permission policy
- trace ECS credentials and a SigV4-signed request
- tell the task role from the execution role
- trace a Kubernetes federation exchange
- diagnose missing, expired and unauthorized credentials

## Check your understanding

??? question "1. What is the difference between an ECS task role and the task execution role?"

    The task role gives the application its permissions. ECS uses the execution role for things like pulling images and writing logs.

??? question "2. Predict: a Pod sends a token whose audience is the Kubernetes API to the cloud credential service. Result?"

    The exchange is denied. The audience does not name the credential service.

??? question "3. Spot the mistake: the trust policy lets any principal in the account assume billing-task."

    Other workloads or people can take Billing's identity. Restrict the trust policy to the ECS tasks service and needed conditions.

??? question "4. Why can a SigV4 request not be replayed for long?"

    The signature includes a timestamp and the request details. AWS rejects old or altered signatures.

??? question "5. Transfer: a GitHub Actions job deploys to AWS. Which two policies do you write?"

    A trust policy that accepts GitHub's OIDC issuer for this repository and branch. A permission policy with only the deployment actions.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Overview: [M2M Authentication, Decide](../../../levels/03-decide/index.md): when platform identity is the right choice.

## Sources

Checked 2026-12-12. Official documentation; examples are not executed.

- [Amazon ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)
- [Amazon ECS task execution IAM role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)
- [AWS Signature Version 4](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv.html)
- [AWS temporary security credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)
- [API Gateway IAM authorization](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html)
- [Kubernetes service account token projection](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/)
