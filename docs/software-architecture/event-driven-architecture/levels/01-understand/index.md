# Event-Driven Architecture: Understand

## What it is

Services in a system must tell each other things. They can ask directly and wait. They can leave a task for later. Or they can announce a fact and let others react. An architecture built mainly on the third way is called event-driven. You find it in online shops, banking, logistics and connected vehicles.

!!! tip "Key idea"

    An event-driven service announces what happened. It does not tell anyone what to do.

## Overview

```mermaid
flowchart TD
    N[One service has news] --> D[Direct call:<br/>ask and wait]
    N --> Q[Queue:<br/>leave a task]
    N --> E[Event:<br/>announce a fact]
    class N caller
    class D,Q,E service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Which ways exist to pass on news?* Three basic ways. Most real systems combine them.

- **Direct call:** the sender waits for the answer.
- **Queue:** the sender leaves a task, and one receiver does it later.
- **Event:** the sender announces a fact, and any number of receivers react.

**Your path through this lesson** (25 minutes, no installation needed)

1. How do a task and a fact differ? (6 min)
2. What changes when the sender announces events? (6 min)
3. Why do events and queues belong together? (6 min)
4. What do events cost you? (7 min)

You need [Design Principles, Level 1](../../../design-principles/levels/01-understand/index.md).

**Example used in this lesson:** an online shop. A customer places order 42. Then the warehouse, billing and email must act.

## Step 1: How do a task and a fact differ?

!!! tip "Key idea"

    A command tells one receiver what to do. An event tells everyone what already happened.

!!! note "Definition: Command"

    A command is a request to one known receiver to do something. **Example:** `SendInvoice` for order 42.

!!! note "Definition: Event"

    An event is a message about a fact that already happened. Its name uses the past tense. **Example:** `OrderPlaced` for order 42.

| Question | Command | Event |
|---|---|---|
| What does it say? | "Do this." | "This happened." |
| How many receivers? | one | none, one or many |
| Who decides the reaction? | the sender | each receiver |

*Who holds the decision?* With a command, the sender decides. With an event, each receiver decides for itself.

```json title="Event: order 42 was placed"
{ "type": "OrderPlaced", "orderId": 42, "total": 129.90 }
```

??? question "Quick check: Is `ReserveStock` a command or an event?"

    A command. It tells the warehouse what to do. The matching event is `StockReserved`.

## Step 2: What changes when the sender announces events?

!!! tip "Key idea"

    With events, you can add a receiver without changing the sender.

!!! note "Definition: Event bus"

    An event bus receives events and passes each one to the receivers that asked for it. **Example:** billing asks for `OrderPlaced`.

With direct calls, Order Service calls the warehouse, billing and email. It must know all three addresses. A new fraud check means a code change in Order Service.

With an event bus, Order Service knows only the bus. The fraud team registers for `OrderPlaced`. Order Service stays unchanged.

```mermaid
flowchart TD
    O[Order Service] -->|OrderPlaced| B[Event bus]
    B --> W[Warehouse]
    B --> I[Billing]
    B --> M[Email]
    B -->|new| F[Fraud check]
    class O caller
    class B infra
    class W,I,M,F service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*Who must change when the fraud check arrives?* Only the fraud team. The arrow from Order Service stays the same.

!!! warning "The event format is still a shared contract"

    Receivers depend on the fields. If you rename `orderId`, you break all of them.

??? question "Quick check: Billing no longer needs `OrderPlaced`. What changes in Order Service?"

    Nothing. Billing removes its registration at the bus.

## Step 3: Why do events and queues belong together?

!!! tip "Key idea"

    The bus decides who gets the event. The queue keeps it until that receiver has time.

!!! note "Definition: Message queue"

    A message queue stores messages until a receiver has processed them. **Example:** 500 waiting invoice jobs.

Many people ask: "Events or a queue?" The two solve different problems. A bus distributes. A queue stores. A common design gives every receiver its own queue behind the bus.

```mermaid
flowchart TD
    B[Event bus] --> Q1[Warehouse queue]
    B --> Q2[Billing queue]
    Q1 --> W[Warehouse]
    Q2 --> I[Billing]
    class B,Q1,Q2 infra
    class W,I service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*What happens if billing is down for ten minutes?* Its queue grows. The warehouse continues. Billing catches up later.

??? question "Quick check: Why not one shared queue for warehouse and billing?"

    In a shared work queue, each message goes to one receiver. The warehouse would take messages that billing also needs.

## Step 4: What do events cost you?

!!! tip "Key idea"

    You trade a simple, immediate flow for independence between services.

!!! note "Definition: Eventual consistency"

    Eventual consistency means that all parts agree after some time, not immediately. **Example:** order 42 exists, but billing learns it two seconds later.

| Topic | Direct calls | Events |
|---|---|---|
| Follow one order | read one call chain | collect traces from many services |
| Data in all services | known when the call returns | correct after a delay |
| One receiver is down | the sender notices at once | the sender does not notice |
| Add a receiver | change the sender | register the receiver |

*When is the trade good?* When several teams react to the same fact and a short delay is acceptable. One team with a small system often gains little.

??? question "Quick check: The customer must see 'payment approved' before leaving the page. Is an event a good fit?"

    No. The customer needs the answer now. Use a direct call for this part.

## Putting it together

```mermaid
sequenceDiagram
    participant C as Customer
    participant O as Order Service
    participant B as Event bus
    participant I as Billing
    C->>O: 1 place order
    O-->>C: 2 order 42 accepted
    O->>B: 3 OrderPlaced
    B->>I: 4 OrderPlaced, via queue
    I->>I: 5 create invoice
```

*Which part is direct and which part uses events?* The customer gets a direct answer. The invoice follows through an event.

**You can now:**

- tell a command from an event
- explain why a new receiver does not change the sender
- explain why a bus and a queue work together
- name the price of events

## Check your understanding

??? question "1. What is the difference between a command and an event?"

    A command tells one receiver what to do. An event states a fact, and each receiver decides how to react.

??? question "2. Explain to a colleague: why use events if direct calls give the same result?"

    The sender does not need to know the receivers. A new or failed receiver does not affect it.

??? question "3. Billing is down for one hour. Each receiver has its own queue. What happens to the warehouse?"

    Nothing. It continues with its own queue. Billing processes its waiting messages later.

??? question "4. Spot the mistake: an event is named `SendWelcomeEmail`."

    That is a command. A fitting event is `CustomerRegistered`. The email service then decides to send a mail.

??? question "5. A customer changes an address. The warehouse shows the old one for three seconds. Is this a bug?"

    Not necessarily. It is eventual consistency. It is a problem only if the business cannot accept the delay.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Trace](../02-trace/index.md): follow one event, also through failures.

## Sources

Checked 2026-12-24. The shop is an example.

- [AWS Decision Guide: SQS, SNS or EventBridge](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/sns-or-sqs-or-eventbridge.html)
- [AWS Decision Guide: application integration](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/application-integration-on-aws-how-to-choose.html)
