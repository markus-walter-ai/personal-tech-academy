# Design principles – Level 1: Learn through examples

A customer places an order for EUR 40. The Order Service saves order 42. The email provider is unavailable. Should the customer lose the order because the email cannot be sent?

Architecture principles help you make decisions like this. They are guides, not rules that always apply.

The first session covers simplicity, responsibilities and dependencies. The second covers failures and asynchronous work. The third covers retries, scaling and the combined design.

You need only general software development knowledge. Read this chapter in three sessions of about 15 minutes. No software installation is necessary. All systems, numbers and failures in this chapter are fictional.

By the end, you can explain the core principles, identify a problem in a diagram and propose an improvement. You can also name a cost or limit of that improvement.

## 1. Start with a simple design

The first version of the Order Service handles a few orders per minute. A web client sends a request. One application validates the request and stores the order in a database.

!!! note "Definition: Design principle"

    A design principle guides a technical decision across many situations. It does not specify a complete solution.

!!! note "Definition: Design pattern"

    A design pattern is a reusable approach to a recurring problem. For example, a queue can hold work for later processing.

!!! note "Definition: KISS"

    KISS means Keep It Simple. Choose the simplest design that meets the current requirements.

```mermaid
flowchart LR
    C[Client] -->|Create order| A[Order Service]
    A -->|Save order 42| D[(Database)]
```

The arrow to the database shows a write operation. The application stores the order before it confirms success.

Now compare a system that has several independently running services for the same small workload.

```mermaid
flowchart LR
    C[Client] --> G[Gateway]
    G --> A[Order Service]
    A --> V[Validation Service]
    A --> P[Price Service]
    A --> D[(Database)]
```

A gateway is a component that forwards client requests to an application. In this example, the other services each perform one separate task.

Each extra network call can fail. Each running service also needs deployment and monitoring. The second design can be useful if the requirements justify it. It is not automatically better.

**Decision:** Start with one well-structured application unless independent deployment or another requirement provides a clear benefit.

**Limit:** Simple does not mean ignoring security, data loss or known growth requirements. A shortcut that violates a requirement is not a good design.

??? question "Check: Should a small application always use microservices?"

    No. An independently running service has an operational cost. Use that approach only when a requirement justifies the cost.

## 2. Separation of concerns and high cohesion

Imagine that one function validates an order, calculates its price, saves it and sends an email. A change to email formatting can accidentally affect the price calculation.

!!! note "Definition: Separation of concerns"

    Separate different responsibilities so that you can understand and change them independently.

!!! note "Definition: Cohesion"

    Cohesion describes how closely the responsibilities inside a component belong together. High cohesion means the responsibilities support one clear purpose.

Compare the designs inside a single application. An arrow means that one part calls another part.

```mermaid
flowchart TD
    subgraph Before[Mixed responsibilities]
        F[One large order function]
        F --> V[Validate]
        F --> P[Calculate price]
        F --> D[Save]
        F --> E[Send email]
    end
    subgraph After[Separate responsibilities]
        O[Order workflow]
        O --> R[Order rules and pricing]
        O --> S[Order storage]
        O --> N[Notification module]
    end
```

The workflow is the sequence of actions needed to process an order. It coordinates the task. The order rules contain related business logic. The storage module handles database access. The notification module handles the message.

A change to the message format now has a clear place. You can test pricing without a working email provider.

**Decision:** Group logic that changes for the same reason. Separate unrelated responsibilities behind clear interfaces.

**Limit:** Do not create a module for every function. Excessive separation adds more interfaces and makes the flow difficult to follow. These modules can still run in one process.

??? question "Check: Do these modules need separate servers?"

    No. Separation of concerns and high cohesion are possible within a single application.

## 3. Loose coupling and information hiding

The Order Service uses an email provider. In the first design, the workflow creates provider-specific requests. It must change if the provider changes.

!!! note "Definition: Coupling"

    Coupling describes how much one component depends on another component. Loose coupling reduces unnecessary dependencies.

!!! note "Definition: Information hiding"

    A component hides internal details behind an interface. An interface describes the operations that another component can use.

```mermaid
flowchart LR
    subgraph Before[Provider details in workflow]
        A[Order workflow] -->|Provider-specific request| E[Email provider A]
    end
    subgraph After[Provider details in adapter]
        B[Order workflow] -->|send confirmation| I[Notification interface]
        I --> AD[Provider adapter]
        AD -->|Provider-specific request| P[Email provider A]
    end
```

An adapter translates the internal notification request into a provider-specific request. The workflow depends on the notification interface. The adapter contains the provider details.

When you replace provider A with provider B, you can change the adapter. The workflow can stay the same if the interface still meets its needs.

**Decision:** Keep external details outside the business logic. Expose a small, meaningful interface.

**Limit:** The workflow still depends on the meaning of the interface. An interface does not remove all dependencies. It also adds code.

??? question "Check: Is loose coupling the same as asynchronous communication?"

    No. A synchronous function call can have a stable interface and low coupling. An asynchronous message can still have tight dependencies on its data format.

## 4. Design for failure and fault isolation

The order workflow stores order 42. It then waits for the email provider. The provider does not respond. The client sees an error and does not know if the order exists.

!!! note "Definition: Fault isolation"

    Fault isolation limits the effect of a failure to a specific part of the system.

!!! note "Definition: Timeout"

    A timeout limits how long a component waits for an operation.

```mermaid
sequenceDiagram
    participant C as Client
    participant O as Order Service
    participant D as Database
    participant E as Email provider
    C->>O: Create order
    O->>D: Save order 42
    D-->>O: Saved
    O->>E: Send confirmation
    Note over O,E: Provider does not respond
    O-->>C: Error after timeout
```

Solid arrows show requests. Dashed arrows show results. The order exists even though the client sees an error. A timeout limits the wait but cannot undo the database write.

Suppose confirmation email is not required for order acceptance. The business permits the email to arrive later. The order can succeed independently of the notification.

```mermaid
flowchart LR
    C[Client] --> O[Order Service]
    O -->|Save order and pending notification| D[(Database)]
    D -->|Read pending work| W[Notification worker]
    W -->|Attempt delivery| E[Unavailable email provider]
    O -->|Order accepted| C
```

A worker is a process that performs background tasks. A database transaction makes a group of database changes succeed or fail together. The application saves the order and pending notification in one transaction.

The worker can attempt delivery later. It must record progress and handle repeated attempts. It must not consume resources without limit.

**Decision:** Define which work is necessary for success. Isolate other work when business rules permit it.

**Limit:** An unavailable payment provider is different. You must not report a successful payment unless you have evidence. A background worker also requires monitoring and recovery.

??? question "Check: Does a timeout prove that an external operation failed?"

    No. The operation may have succeeded before its response was lost.

## 5. Asynchronous communication

The email worker can be unavailable when the Order Service accepts an order. The service must not lose pending work.

!!! note "Definition: Asynchronous communication"

    The sender does not wait for the receiver to finish the requested work. The receiver can process the work later.

!!! note "Definition: Queue"

    A queue holds messages or work items until a consumer can process them. A durable queue retains accepted messages across supported failures.

```mermaid
flowchart LR
    O[Order Service] -->|Store pending work| D[(Database)]
    D -->|Relay pending work| R[Relay]
    R -->|Publish notification job| Q[Queue]
    Q -->|Deliver job| W[Notification worker]
    W -->|Send| E[Email provider]
```

A relay is a component that forwards work between systems. The relay reads pending work from the database and publishes it to the queue. The worker receives a notification job and attempts delivery. The queue decouples the time of publishing from the time of processing.

Assume that 100 jobs arrive each minute and the worker processes 80. The backlog grows by 20 jobs each minute. After five minutes, 100 extra jobs are waiting.

A queue absorbs short bursts. It does not create unlimited capacity. The system needs limits, monitoring and a plan for excess work.

**Decision:** Use asynchronous work if the caller does not need the final result immediately.

**Limit:** Duplicate delivery, delay and message ordering require explicit design. If the relay publishes twice, the consumer must handle duplicate messages. A queue does not guarantee exactly-once business effects.

??? question "Check: Can the queue fix a permanent capacity shortage?"

    No. If jobs arrive faster than they are processed for a long time, the backlog continues to grow.

## 6. Idempotency

The customer creates an order for EUR 40. The server saves it, but the response is lost. The client sends the same request again.

!!! note "Definition: Idempotency"

    Repeating the same logical operation has no additional intended effect after the first successful operation.

!!! note "Definition: Idempotency key"

    An idempotency key identifies one logical request. The client reuses this key when it retries that request.

```mermaid
sequenceDiagram
    participant C as Client
    participant O as Order Service
    participant D as Database
    C->>O: Create order, key K123
    O->>D: Save order 42 and key K123
    D-->>O: Saved
    Note over C,O: Response lost
    C->>O: Retry with key K123
    O->>D: Find result for K123
    D-->>O: Existing order 42
    O-->>C: Order 42
```

Without a key, a second request might create order 43. With the key, the service can recognize the original request.

The service must scope the key to the caller and operation. It must store the key and order atomically. Atomic changes succeed or fail together. Concurrent requests must not create two orders. The service rejects a reused key with different request data.

**Decision:** Design operations that change important data so that a safe retry is possible.

**Limit:** The service needs storage, a key retention policy and concurrency control. An order key alone does not make an external payment idempotent.

??? question "Check: What if the customer really wants two identical orders?"

    Use two different keys. Identical request data does not always mean identical intent.

## 7. Stateless design and horizontal scaling

The application initially stores temporary shopping carts inside its own memory. A second running copy of the application cannot read a cart from the first copy.

!!! note "Definition: Stateless service instance"

    A stateless service instance does not require session data from its own memory to process a later request. The application can still store business data in shared storage.

!!! note "Definition: Horizontal scaling"

    Horizontal scaling changes capacity by changing the number of running instances.

!!! note "Definition: Load balancer"

    A load balancer distributes requests or connections across available instances.

```mermaid
flowchart TD
    subgraph Before[Local session state]
        C[Client] --> L[Load balancer]
        L --> A[Instance A: cart 7]
        L --> B[Instance B: no cart]
    end
    subgraph After[Shared session state]
        C2[Client] --> L2[Load balancer]
        L2 --> A2[Instance A]
        L2 --> B2[Instance B]
        A2 --> D[(Shared data store)]
        B2 --> D
    end
```

The arrows from the load balancer show possible request destinations. Both instances in the second design can read cart 7 from shared storage.

Assume one instance can process 100 requests per second. Three instances may process up to 300 under ideal conditions. If the database supports only 150 requests per second, adding more application instances cannot remove that limit.

**Decision:** Store durable business data and required session state outside replaceable instances. Measure the actual bottleneck before scaling. A bottleneck is the resource that limits the capacity of the system.

**Limit:** Shared storage adds network latency and can become a failure point. Stateless instances do not guarantee availability. The data store and the network also need a suitable design.

??? question "Check: Does stateless mean that the application cannot use a database?"

    No. It means later requests do not depend on session data held only in one particular instance.

## 8. Combine the principles and evaluate the cost

The example has grown from one application to two main roles: accepting orders and delivering notifications. The notification worker can run separately. The Order Service can run as several instances.

```mermaid
flowchart TD
    C[Client] --> L[Load balancer]
    L --> A[Order instance A]
    L --> B[Order instance B]
    A -->|Order and key| D[(Database)]
    B -->|Order and key| D
    D -->|Pending work| R[Relay]
    R --> Q[Queue]
    Q --> W[Notification worker]
    W --> E[Email provider]
```

Requests travel from the client through the load balancer to one order instance. The database holds orders, keys and pending work. The lower path handles notifications separately.

This is one possible design, not a required target. The original small application may be sufficient for a small workload. Each added component must solve a problem.

!!! note "Definition: Trade-off"

    A trade-off occurs when an improvement in one property creates a cost or disadvantage in another property.

| Decision | Benefit | Cost or new risk |
| --- | --- | --- |
| Split responsibilities into modules | Easier changes and tests | More interfaces |
| Isolate notifications | Orders can succeed during email failure | Delayed email, recovery logic |
| Add a queue | Absorb bursts and decouple processing time | Backlog and duplicate delivery |
| Use idempotency keys | Avoid duplicate orders on retry | Storage and concurrency control |
| Add stateless instances | More capacity and replaceable instances | Shared storage load and cost |

## Check your understanding

Try each question before opening its answer.

1. An email provider fails. Which principle helps keep order acceptance available?
2. A client retries a request after a lost response. Which principle prevents duplicate orders?
3. One application function does unrelated jobs. Which two principles can improve the code?
4. A new application has ten orders per day. Is a queue always necessary?
5. The database is at capacity. Will more application instances always help?

??? question "Show answers"

    1. Fault isolation. Separate notification work if the business permits delayed delivery.
    2. Idempotency. Reuse a key and enforce the intended effect atomically.
    3. Separation of concerns and high cohesion.
    4. No. KISS requires a benefit that justifies the additional component.
    5. No. Measure the bottleneck. More instances can increase database load.

## Summary and practice

You can identify the problem, name a principle, explain a possible solution and name a disadvantage. This is the target of Level 1. Production competence requires further evidence.

- [Architecture exercise: repair a failing checkout](practice.md) — 15 min.
- [Interview question](interview.md) and [quiz](quiz.md).
- Return to the [topic overview](../../index.md).

The next planned level will explain concrete mechanisms, including failure boundaries, delivery semantics and consistency. It is not available yet.

## Sources

Reference links for verification (2026-12-08; full source retrieval not confirmed). These are conceptual sources; no cloud product or API version is required.

- [Microsoft Azure Architecture Center: Design principles](https://learn.microsoft.com/azure/architecture/guide/design-principles/) — design for evolution, failure, scale and business needs.
- [Microsoft Azure Architecture Center: Minimize coordination](https://learn.microsoft.com/en-us/azure/architecture/guide/design-principles/minimize-coordination) — asynchronous work, state and duplicate handling.
- [AWS Builders' Library: Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) — caller-provided keys, atomicity and semantic intent.

The diagrams and numbers are original illustrative examples, not measured results. Mermaid rendering and runtime behavior have not been tested for this revision.
