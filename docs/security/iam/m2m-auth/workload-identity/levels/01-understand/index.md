# Workload identity: Understand

## What it is

Workload identity means that the platform running a program gives it an identity and temporary credentials. The program stores no permanent key. Cloud services, Kubernetes and CI systems such as GitHub Actions all offer this. It removes the most common leak: a secret copied into code, images or configuration.

!!! tip "Key idea"

    The platform vouches for the program at runtime, so there is no permanent secret to store or leak.

## Overview

```mermaid
flowchart LR
    P[Platform] -->|temporary credentials| B[Program]
    B -->|signed request| T[Target]
    class P infra
    class B caller
    class T service
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Who takes part?* The platform gives credentials to the program, and the target verifies them.

**Your path through this lesson** (15 minutes, no installation needed)

1. Why not keep a permanent key in the configuration? (3 min)
2. How does the platform supply credentials? (4 min)
3. What is federation? (4 min)
4. Do I still need permissions? (4 min)

You need only general knowledge of HTTP. **Example used in this lesson:** Billing Service runs on Amazon ECS. It reads order 42 from Order Service behind API Gateway.

## Step 1: Why not keep a permanent key in the configuration?

!!! tip "Key idea"

    A permanent key in code or configuration works for anyone who copies it, for months.

!!! note "Definition: Workload"

    A workload is a running program, job or service. Its identity should be separate from any person's account.

| Where a permanent key ends up | Who can copy it |
|---|---|
| source code repository | everyone with read access, forever in history |
| container image | everyone who can pull the image |
| environment variable | anyone who can inspect the process |

*Where do permanent keys leak?* Wherever the configuration travels.

??? question "Quick check: A key was deleted from the repository last week. Is it safe now?"

    No. It is still in the history and in every clone. It must be rotated.

## Step 2: How does the platform supply credentials?

!!! tip "Key idea"

    The platform hands the running program short-lived credentials and renews them automatically.

!!! note "Definition: Temporary credentials"

    Temporary credentials are issued for a short time, often minutes to hours, and expire by themselves.

```mermaid
sequenceDiagram
    participant P as Platform
    participant B as Billing Service
    participant O as Order Service
    P-->>B: 1. temporary credentials (1 h)
    B->>O: 2. request signed with them
    Note over O: valid signature? allowed?
    O-->>B: 3. 200
    P-->>B: 4. fresh credentials before expiry
```

*How long do the credentials live?* Short, and the platform renews them before they expire.

=== "Generic"

    The program asks a local endpoint of the platform, usually through its SDK.

=== "AWS"

    On Amazon ECS, a task role supplies temporary AWS credentials. The SDK fetches and renews them. Billing Service signs its request with AWS Signature Version 4.

??? question "Quick check: Must the program code handle renewal?"

    Usually not. The platform SDK fetches and renews the credentials.

## Step 3: What is federation?

!!! tip "Key idea"

    Federation lets a target trust an identity issued by another system, under conditions you define.

!!! note "Definition: Federation"

    Federation is a trust relationship in which one system accepts identities issued by another. **Example:** AWS trusts tokens issued by GitHub Actions for one repository.

| Program runs on | Identity from | Trusted by |
|---|---|---|
| GitHub Actions | GitHub OIDC token | AWS role via federation |
| Kubernetes | service account token | cloud provider via federation |
| Amazon ECS | task role | AWS directly |

*Who trusts whom?* The target defines which outside issuer and which program it accepts.

On AWS, the role's trust policy names GitHub as issuer and limits it to one repository and branch:

```json title="AWS IAM trust policy: federation with GitHub"
{"Effect": "Allow",
 "Principal": {"Federated": "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"},
 "Action": "sts:AssumeRoleWithWebIdentity",
 "Condition": {"StringEquals": {
   "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
   "token.actions.githubusercontent.com:sub": "repo:shop/billing:ref:refs/heads/main"}}}
```

??? question "Quick check: Why does a CI pipeline with federation need no stored cloud key?"

    It receives a fresh identity token per run and exchanges it for temporary cloud credentials.

## Step 4: Do I still need permissions?

!!! tip "Key idea"

    Platform identity answers who is calling; the target must still limit what that identity may do.

| Caller | Result |
|---|---|
| Billing task, role allows reading orders | 200 |
| Billing task, request to delete an order | 403 |
| program without the role | rejected |

*What does the target decide?* Identity alone allows nothing; the permission policy decides.

!!! warning "One role for everything is a trap"

    If all workloads share one broad role, a single compromised program can do everything that role can.

??? question "Quick check: Does platform identity remove all need for permissions?"

    No. The target still checks what the assigned identity may do.

## Putting it together

```mermaid
flowchart TD
    P[Platform assigns identity] --> C[Temporary credentials]
    C --> R[Signed request]
    R --> D{Allowed by policy?}
    D -->|yes| OK[200]
    D -->|no| X[403]
    class OK ok
    class X fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*What happens from platform to answer?* Identity and credentials come from the platform; permission comes from the policy.

**You can now:**

- explain why permanent keys in configuration are risky
- describe how a platform supplies temporary credentials
- explain federation with a CI example
- separate identity from permission

## Check your understanding

??? question "1. Who supplies, uses and verifies the credentials in the example?"

    The platform supplies them and Billing Service signs its request with them. API Gateway verifies them and checks the permission.

??? question "2. Why prefer a workload-specific identity to a permanent key shared by several jobs?"

    Separate attribution and permissions, temporary credentials, and no permanent key in the configuration.

??? question "3. Spot the mistake: 'Our pipeline uses an AWS access key stored as a CI secret, rotated yearly.'"

    A long-lived key can leak and works for a year. Use OIDC federation so each run gets temporary credentials.

??? question "4. Predict: the temporary credentials expired and the SDK cannot renew them. What happens?"

    Requests fail authentication until fresh credentials arrive. Do not add a permanent fallback key.

??? question "5. Transfer: Billing Service must call a vendor API that knows nothing about AWS. Does the task role help?"

    Not directly. The vendor does not understand AWS credentials. The task role can, however, read the vendor key from a secret manager.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Trace](../02-trace/index.md): trust and permission policies, ECS and SigV4, Kubernetes federation, diagnosis.
- Overview: [M2M Authentication](../../index.md) compares workload identity with the other approaches.

## Sources

Checked 2026-12-12. Official documentation; examples are not executed.

- [Amazon ECS task IAM roles](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)
- [AWS temporary security credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)
- [Configuring OpenID Connect in Amazon Web Services (GitHub Actions)](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services)
- [Kubernetes service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)
