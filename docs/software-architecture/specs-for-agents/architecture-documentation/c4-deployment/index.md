# C4 Deployment: Production, Test and E2E

**The question of this page:** What runs where in test and production, and where do end-to-end tests run?

You run the same software several times: for customers, for tests and on your laptop. Each of these places is an environment. A C4 deployment diagram describes exactly one of them.

!!! tip "Key idea"

    The number of copies is only one difference. Environments also differ in purpose, data, connected partners and access rights.

!!! note "Definition: Environment"

    An environment is a complete, separate place where the software runs for one purpose. **Example:** production serves real customers, and test serves the team.

## What differs between test and production?

The example is a fictional online shop. An *Order Service* accepts orders, and a *Mail Service* sends confirmations through an external mail provider.

| | Test | Production |
|---|---|---|
| Purpose | find mistakes | serve customers |
| Users | team and automatic tests | real customers |
| Data | invented orders | real orders |
| Mail provider | fake, sends nothing | real |
| Copies | 1 per service | 2 or more per service |
| Database | small, can be deleted | standby copy and backups |
| Access | whole team | few people, logged |
| If it fails | the team waits | the shop loses orders |

*Which differences matter most?* Data and partners. A test must never send mail to a real customer or change a real order.

## Production

```mermaid
flowchart TD
    U[Customer] -->|HTTPS| L[Load balancer]
    L --> O
    subgraph C[Production cluster]
        O[Order Service<br/>2 copies] -->|order message| M[Mail Service<br/>2 copies]
    end
    O -->|stores| D[(Order database<br/>with standby)]
    M -->|sends| P[Real mail provider]
    class U caller
    class O,M,D service
    class L infra
    class P authority
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*What must survive a failure?* Each service has a second copy. The database has a standby that can take over.

## Test, with end-to-end tests

```mermaid
flowchart TD
    E[E2E tests<br/>in the pipeline] -->|HTTPS| O
    subgraph C[Test cluster]
        O[Order Service<br/>1 copy] -->|order message| M[Mail Service<br/>1 copy]
    end
    O -->|stores| D[(Test database<br/>invented data)]
    M -->|sends| F[Fake mail provider]
    E -.->|checks mail| F
    class E caller
    class O,M,D service
    class F infra
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*What changed?* The tests take the place of the customer. A fake takes the place of the mail provider and records each mail, so that the tests can check it.

## What does E2E mean, and where does it belong?

!!! note "Definition: End-to-end test (E2E)"

    An end-to-end test uses the running system from outside, like a user. It checks a complete flow through all parts.

E2E is **not an environment**. It is a kind of test. It needs an environment in which all parts run together. Usually that is the test environment.

| Kind of test | What runs | Where |
|---|---|---|
| Unit test | one function | laptop and pipeline |
| Integration test | one service with its database | pipeline |
| E2E test | all services together | test environment |
| Smoke test | a few harmless requests | production, after a release |

*Which test needs a deployment diagram?* Mainly the E2E test. It depends on what is deployed and connected.

This is one E2E test for the shop:

```text title="E2E test: a new order leads to a confirmation mail"
1. Send POST /orders with product p-7 and quantity 2.
2. Expect status 201 and an order number.
3. Read the order. Expect the status "accepted".
4. Ask the fake mail provider. Expect exactly one mail
   with this order number within 60 seconds.
```

Such tests are slow and fail for many reasons. So write only a few, for the most important flows. Check details with unit and integration tests.

!!! warning "A green E2E test does not prove production"

    The fake provider always answers. The real one can be slow or down. The diagram shows this gap, so plan a separate check for it.

## How does a version reach production?

Build the software once. Then run this same version in each environment. Only the configuration changes.

```mermaid
flowchart TD
    B[Build version 1.8.0] --> T[Test:<br/>E2E tests]
    T -->|green| S[Staging:<br/>final check]
    S -->|approved| P[Production:<br/>smoke test]
    T -->|red| X[Stop]
    class B infra
    class T,S service
    class P ok
    class X fail
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Why build only once?* Otherwise production runs something that nobody tested.

**Staging** is an optional environment that is as similar to production as possible. Use it when a wrong release would be expensive. Small teams often start with test and production.

```yaml title="Configuration: same version, two environments"
test:
  version: 1.8.0
  copies: 1
  database: orders-test
  mail_provider: http://fake-mail
production:
  version: 1.8.0
  copies: 2
  database: orders-prod
  mail_provider: https://mail.example.com
```

Passwords do not belong in this file. Each environment reads its own from a secret store.

## What belongs in your deployment document?

Draw production first. Then draw test only if it differs in structure, as in this example. For everything else, one table is enough:

- **Name and purpose** of each environment
- **Nodes:** cluster, database server, and what runs on them
- **Data:** real, invented or anonymized
- **Partners:** real or fake
- **Tests** that run there
- **Known gaps** compared with production

In arc42 this is chapter 7, the deployment view.

??? info "Optional: the same setup on AWS"

    Use separate AWS accounts for test and production. Accounts are isolated from each other by default, so a mistake in test does not reach real data.

    | Part | Test account | Production account |
    |---|---|---|
    | Services | Amazon ECS, 1 task each | Amazon ECS, 2 tasks each in two zones |
    | Database | Amazon RDS, one instance | Amazon RDS Multi-AZ |
    | Entry | Application Load Balancer | Application Load Balancer |
    | Passwords | Secrets Manager | Secrets Manager |

    An Availability Zone is a separate location inside an AWS region. With Multi-AZ, RDS keeps a synchronous standby in another zone and switches to it after a failure. A Multi-AZ instance with one standby does not serve reads from it.

## Test yourself

??? question "Is E2E an environment like test and production?"

    No. E2E is a kind of test. It runs in an environment where all parts work together, usually test.

??? question "The E2E tests are green, but customers get no mail. What does the deployment diagram tell you?"

    Test uses a fake mail provider, and production uses the real one. The connection to the real provider was never tested.

??? question "A team copies the production database into test. What is the problem?"

    Real customer data is now open to the whole team. Tests could also contact real customers. Use invented or anonymized data.

??? question "Test runs one copy, production runs two. Which mistake can the tests miss?"

    A mistake that appears only with several copies. For example, both copies process the same message.

## Where this fits

The [introduction to arc42 and C4](../levels/01-understand/index.md) explains containers and zoom levels. [API contracts](../../api-contracts/index.md) help to check two services without a complete environment.

## Sources

Checked 2026-12-28. The shop, versions and addresses are fictional. The AWS setup was not deployed.

- [C4 model: deployment diagram](https://c4model.com/diagrams/deployment)
- [The Twelve-Factor App: dev/prod parity](https://12factor.net/dev-prod-parity)
- [The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html)
- [Amazon RDS: Multi-AZ DB instance deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html)
- [AWS: organizing your environment with multiple accounts](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html)
