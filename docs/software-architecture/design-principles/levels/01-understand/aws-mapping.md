# Design principles: AWS mapping

This unit is optional. It maps each generic example from [Level 1](index.md) to one possible AWS implementation of the same fictional Order Service. Read the generic step first, then the matching section here. No AWS account or deployment is required; this is a conceptual reference, not a production-ready design.

## AWS example: Start with one application

!!! note "Definition: Amazon ECS and AWS Fargate"

    Amazon Elastic Container Service (ECS) manages container workloads. AWS Fargate provides compute capacity without requiring you to manage the underlying servers.

!!! note "Definition: Amazon RDS"

    Amazon Relational Database Service (RDS) manages relational database infrastructure. RDS for PostgreSQL runs the PostgreSQL database engine.

Run the whole Order Service as one ECS service on Fargate. Use an Application Load Balancer (ALB) to forward HTTP requests to running application instances. Store orders in RDS for PostgreSQL.

```mermaid
flowchart TD
    C[Client] -->|HTTPS request| L[Application Load Balancer]
    L -->|HTTP request| E[ECS service on Fargate]
    E -->|SQL write| D[(RDS PostgreSQL)]
```

The application validates the request and stores order 42 in PostgreSQL. All business functions remain in one application.

**Why this fits:** One application is easier to manage than several unnecessary services. AWS manages parts of the underlying infrastructure.

**Application responsibility:** Implement the order rules and database writes. Configure application access to RDS and the load balancer.

**Limit:** Fargate, the load balancer and RDS incur costs. For a very small system, simpler hosting may be sufficient. Network and security configuration are not shown.

**Read more:** [Fargate and load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html) · [RDS overview](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html).

## AWS example: Separate responsibilities inside one container

!!! note "Definition: Amazon SES"

    Amazon Simple Email Service (SES) accepts requests to send email.

Keep the order workflow, pricing, storage and notification code as separate modules in the same container. Deploy them together as one ECS service.

```mermaid
flowchart TD
    subgraph ECS[Order Service on ECS Fargate]
        O[Order workflow] --> P[Pricing module]
        O --> S[Storage module]
        O --> N[Notification module]
    end
    S -->|SQL| D[(RDS PostgreSQL)]
    N -->|Send email request| E[Amazon SES]
```

The storage module accesses RDS. The notification module calls SES. The pricing module does not need to know about either service.

**Why this fits:** The pricing rules have a clear purpose. You can test them without AWS credentials or an email provider. The module boundaries exist in your code, not in ECS.

**Application responsibility:** Define and test the module interfaces. Keep pricing logic independent of storage and email clients.

**Limit:** The modules still share a running process and a deployment. They cannot scale independently. An accepted SES request does not guarantee delivery to the recipient.

**Read more:** [How SES sends email](https://docs.aws.amazon.com/ses/latest/dg/send-email-concepts-process.html).

## AWS example: Hide SES behind an adapter

Use a notification interface in the Order Service. Implement an adapter that sends email with the AWS software development kit (SDK). The SDK is a library that lets application code call AWS services.

```mermaid
flowchart TD
    O[Order workflow] -->|send confirmation for order 42| I[Notification interface]
    I --> A[SES adapter]
    A -->|AWS SDK request| S[Amazon SES]
```

The workflow passes the order identifier and the recipient. The adapter creates the SES request. Only the adapter needs to know the AWS request format.

In a test, replace the SES adapter with an adapter that records the request in memory. The test can check the recipient and order identifier without sending a real email.

**Why this fits:** You can replace an external provider or test the workflow independently. The provider-specific code stays behind one boundary.

**Application responsibility:** Implement the adapter and interface. Configure permissions and map provider errors to the interface contract.

**Limit:** The interface still defines a contract. It cannot hide differences in delivery guarantees or provider limits. The application must configure permissions and handle SES errors.

**Read more:** [SES API and SDK](https://docs.aws.amazon.com/ses/latest/dg/send-email-api.html) · [AWS Well-Architected: loosely coupled dependencies](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp02.html).

## AWS example: Keep order acceptance available during an email failure

Run a separate notification worker as another ECS service on Fargate. Give the worker its own compute resources. Keep the pending email work in RDS with the order.

!!! note "Definition: Transactional outbox"

    A transactional outbox stores a pending event or job in the same database transaction as the business change.

![The client creates order 42. The order service commits the order and pending notification together and confirms acceptance. A separate worker reads the pending work; the email provider fails. Acceptance is not undone.](diagrams/aws-fault-isolation.svg){ .academy-diagram }

*AWS · Isolate email failure.*

The Order Service commits the order and the outbox row together. It returns success after the commit. The worker reads pending jobs and tries to send them.

If SES is unavailable, the worker can retry later. The order remains accepted. The worker needs controlled retry delays and a way to track failed jobs.

**Why this fits:** Email work has a separate execution boundary. A slow email request does not occupy an order request handler.

**Application responsibility:** Implement the outbox transaction, worker recovery and retry policy. Limit worker resources to protect order processing.

**Limit:** Both ECS services still use RDS. Too many worker database requests can affect order acceptance. Limit worker concurrency and database connections. Email delivery can also be ambiguous when a response is lost.

**Read more:** [AWS Prescriptive Guidance: transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html).

## AWS example: Buffer background work with Amazon SQS

!!! note "Definition: Amazon SQS"

    Amazon Simple Queue Service (SQS) stores messages for later processing. A standard queue can deliver the same message more than once.

Add SQS when the notification worker needs a separate buffer. Keep the outbox in RDS. A relay publishes committed outbox entries to SQS.

![Order and outbox are committed in RDS. A relay publishes to SQS. A notification ECS worker receives a job, sends through SES and deletes the message after successful processing.](diagrams/aws-sqs-flow.svg){ .academy-diagram }

*AWS · Buffer notification jobs.*

The worker receives a message. SQS temporarily hides that message from other consumers. The worker deletes it after successful processing. If the worker fails before deletion, SQS can deliver it again.

With 100 new jobs and 80 completed jobs per minute, the queue grows by 20 jobs per minute. Adding workers may help if SES and RDS have enough capacity.

**Why this fits:** The order workflow and notification processing do not need to run at the same time. A queue absorbs short bursts.

**Application responsibility:** Implement the relay and consumer. Handle repeated jobs, monitor backlog and track work that cannot complete.

**Limit:** SQS does not make the database write and the message publication atomic. The outbox addresses that gap. Duplicate and out-of-order messages remain possible. A lost response from SES can still cause duplicate email.

**Read more:** [SQS standard queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html) · [Visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html).

## AWS example: Use PostgreSQL on RDS to prevent duplicate orders

Keep the same RDS PostgreSQL database. Store a caller identifier, the operation, key K123, the request data or its fingerprint, and the order identifier.

!!! note "Definition: Unique constraint"

    A unique constraint prevents more than one database row from having the same specified key values.

Add a unique constraint to the combination of caller, operation and idempotency key. Store the key record, order and outbox entry in one transaction.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as ECS task A
    participant B as ECS task B
    participant D as RDS PostgreSQL
    C->>A: Create order, K123
    A->>D: Commit order 42 and K123
    Note over C,A: Response lost
    C->>B: Retry with K123
    B->>D: Check existing key and request data
    D-->>B: Existing order 42
    B-->>C: Order 42
```

The second request can reach a different ECS task. Both tasks use the same database. The unique constraint protects against two concurrent inserts for the same key. The application must resolve a conflicting insert and read the committed result.

**Why this fits:** The idempotency record and the order share one database transaction. A lost response does not require the original ECS task to remain available.

**Application responsibility:** Define the key scope and request comparison. Handle conflicting inserts and return the committed order.

**Limit:** RDS does not implement business idempotency for you. The application defines the key scope, validates repeated request data and sets a retention policy. External effects need separate protection.

**Read more:** [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) · [AWS Builders' Library: safe retries](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/).

## AWS example: Scale ECS tasks without losing the shopping cart

!!! note "Definition: ECS task"

    An ECS task is a running instance of a task definition. In this example, one task runs one Order Service container.

!!! note "Definition: ECS Service Auto Scaling"

    ECS Service Auto Scaling adjusts the desired number of tasks based on configured scaling policies.

!!! note "Definition: Amazon CloudWatch"

    CloudWatch collects operational measurements, such as CPU usage or request counts. A measurement over time is called a metric.

Store cart 7 in shared RDS storage, not only in the memory of one ECS task. Configure the Application Load Balancer to distribute traffic to healthy tasks.

![The load balancer sends requests to healthy ECS Fargate tasks that access shared RDS storage. CloudWatch metrics inform Service Auto Scaling, which changes the desired task count of the ECS service.](diagrams/aws-ecs-scaling.svg){ .academy-diagram }

*AWS · Scale replaceable tasks.*

Solid arrows show requests and database access. Dashed arrows show scaling and management actions. Configure a scaling policy with a suitable metric and minimum and maximum task counts.

If three tasks each support 100 requests per second, the theoretical application capacity is 300. If RDS limits the system to 150 requests per second, more tasks do not fix that limit.

**Why this fits:** Any healthy task can process a later cart request. ECS can add or remove tasks without losing cart data stored in RDS.

**Application responsibility:** Store session data outside tasks. Configure scaling limits, health checks and suitable metrics.

**Limit:** Scaling takes time and does not guarantee availability. More tasks increase database load and cost. Choose metrics from real measurements.

**Read more:** [ECS service scaling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-auto-scaling.html) · [Choosing scaling metrics](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-autoscaling-best-practice.html).

## AWS example: Put the decisions together

The examples describe one possible evolution of the same AWS system. The diagram does not require all components for a small workload.

![The client uses a load balancer and two order instances. Both write orders, keys and pending work to one database. A relay sends jobs to a queue, and a worker sends confirmation email.](diagrams/aws-combined-order-service.svg){ .academy-diagram }

*AWS · Combined Order Service.*

The top path accepts orders. The bottom path sends confirmation email later. The database protects the order and key in one transaction. The queue buffers work. Each service solves a specific problem.

| Need | AWS component or mechanism | What you still design |
| --- | --- | --- |
| Run one application | ECS on Fargate | Module boundaries and deployment |
| Store orders | RDS for PostgreSQL | Transactions and constraints |
| Separate email work | ECS worker and outbox | Failure handling and resource limits |
| Buffer notifications | SQS | Duplicate handling and backlog policy |
| Send email | SES | Adapter and delivery failure handling |
| Scale the application | ALB and ECS Service Auto Scaling | Shared state, capacity and metrics |

**Why this fits:** Each added component solves a specific problem from the generic example.

**Application responsibility:** Implement the business logic, secure the resources and monitor failures. Test the order and notification paths separately.

**Limit:** This is a conceptual reference, not a production-ready deployment. Production also requires identity and access control, network boundaries, monitoring, recovery, backups and cost management.

??? question "AWS transfer check: Does SQS alone guarantee that every saved order produces exactly one confirmation email?"

    No. The order write and message publication need a reliable handoff, such as the outbox. SQS messages can be delivered again. The email sending operation needs its own duplicate and failure handling.

[Back to Level 1](index.md)
