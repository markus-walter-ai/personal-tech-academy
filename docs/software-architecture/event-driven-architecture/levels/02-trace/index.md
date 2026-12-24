# Event-Driven Architecture: Trace

## What it is

This level follows one event from the order to the invoice. First everything works. Then things fail: a receiver is down, a message arrives twice, an event is lost, and two events swap places. For each failure you see the standard repair. The examples use Amazon Web Services (AWS).

!!! tip "Key idea"

    The bus and the queue handle delivery. Your code must handle duplicates, lost events and wrong order.

## Overview

```mermaid
flowchart TD
    O[Order Service] --> B[Event bus]
    B --> Q[Billing queue]
    Q --> I[Billing]
    Q -->|failed too often| D[Dead-letter queue]
    class O caller
    class B,Q infra
    class I service
    class D fail
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Which stations does the event pass?* Bus, queue, billing. Messages that keep failing go to a separate queue.

**Your path through this lesson** (35 minutes, no installation needed)

1. How does an event find its receiver? (7 min)
2. What happens when billing is down? (7 min)
3. What happens when a message arrives twice? (7 min)
4. How can an event get lost before the bus? (7 min)
5. What happens when events arrive in the wrong order? (7 min)

You need [Level 1](../01-understand/index.md).

**Example used in this lesson:** order 42 costs 129.90 euros. Amazon EventBridge is the bus. Amazon Simple Queue Service (SQS) provides the queue.

## Step 1: How does an event find its receiver?

!!! tip "Key idea"

    The receiver describes the events it wants. The bus compares every event with that description.

!!! note "Definition: Event pattern"

    An event pattern lists the values that an event must have. **Example:** source `shop.orders` and type `OrderPlaced`.

```json title="Event: what Order Service publishes"
{
  "source": "shop.orders",
  "detail-type": "OrderPlaced",
  "detail": { "orderId": 42, "total": 129.90, "version": 1 }
}
```

```json title="Event pattern: billing wants orders above 100 euros"
{
  "source": ["shop.orders"],
  "detail-type": ["OrderPlaced"],
  "detail": { "total": [{ "numeric": [">", 100] }] }
}
```

| Event | Match? | Reason |
|---|---|---|
| `OrderPlaced`, total 129.90 | yes | all values match |
| `OrderPlaced`, total 20.00 | no | total is not above 100 |
| `OrderCancelled`, total 129.90 | no | wrong type |

*Who does the filtering?* The bus. Billing never sees the other events, and Order Service does not know the pattern.

!!! warning "EventBridge has two kinds of bus"

    AWS recommends the newer custom event bus for new applications. It uses subscribers with filters. The classic bus uses rules with targets.

??? question "Quick check: An event matches no pattern. Does Order Service get an error?"

    No. The event was published correctly. No receiver asked for it.

## Step 2: What happens when billing is down?

!!! tip "Key idea"

    A message stays in the queue until billing deletes it. After too many failed attempts, it moves aside.

!!! note "Definition: Visibility timeout"

    The visibility timeout hides a received message from other workers for a set time. **Example:** 30 seconds, the SQS default.

!!! note "Definition: Dead-letter queue"

    A dead-letter queue collects messages that failed too often. **Example:** a message with a broken field, after five attempts.

```mermaid
sequenceDiagram
    participant Q as Billing queue
    participant I as Billing worker
    participant D as Dead-letter queue
    Q->>I: 1 message for order 42
    Note over I: worker crashes
    Note over Q: 30 seconds pass
    Q->>I: 2 same message again
    I->>Q: 3 delete after success
    Note over Q,D: after 5 failures, move aside
```

*Why is nothing lost?* The worker deletes the message only after success. A crash before that makes the message visible again.

```json title="Queue setting: move a message aside after 5 attempts"
{ "deadLetterTargetArn": "arn:aws:sqs:eu-central-1:111122223333:billing-dlq",
  "maxReceiveCount": 5 }
```

Someone must watch the dead-letter queue. Set an alarm for the first message in it.

??? question "Quick check: The worker deletes the message first and then creates the invoice. What can go wrong?"

    If the worker crashes in between, the message is gone and no invoice exists.

## Step 3: What happens when a message arrives twice?

!!! tip "Key idea"

    Expect duplicates. Make the second delivery harmless.

!!! note "Definition: Idempotent"

    An operation is idempotent if repeating it does not change the result again. **Example:** order 42 gets one invoice, even after two messages.

A worker can create the invoice and crash before it deletes the message. SQS then delivers it again. EventBridge can also deliver an event more than once.

```python title="Billing worker: one invoice per order, even with duplicates"
def handle(db, event):
    order_id = event["detail"]["orderId"]
    try:
        with db:  # one transaction
            db.execute("INSERT INTO invoice(order_id, total) VALUES (?, ?)",
                       (order_id, event["detail"]["total"]))
        return "created"
    except sqlite3.IntegrityError:  # order_id is unique
        return "duplicate ignored"
```

```text title="Output: the same event delivered twice"
created
duplicate ignored
invoices in database: 1
```

| Delivery | Database | Result |
|---|---|---|
| first | no row for order 42 | invoice created |
| second | row exists | ignored |

*Who prevents the second invoice?* The unique order number in the database, not the queue.

??? question "Quick check: Why not check first with SELECT and then INSERT?"

    Two workers can check at the same time and both find nothing. The unique column stops the second insert.

## Step 4: How can an event get lost before the bus?

!!! tip "Key idea"

    Save the event in the same transaction as the order. Publish it afterwards.

!!! note "Definition: Transactional outbox"

    A transactional outbox is a table for unsent events. The service writes it together with the business data.

Order Service saves order 42 and then publishes the event. If it crashes in between, the order exists but nobody hears about it.

| Crash happens | Without outbox | With outbox |
|---|---|---|
| before the save | no order, no event | no order, no event |
| after the save | order, event lost | order, event sent later |
| after the publish | order, event sent | order, event may be sent twice |

*Which row is the problem?* The second one. The outbox repairs it, but it can create duplicates. Step 3 makes them harmless.

```sql title="One transaction: order and unsent event"
BEGIN;
INSERT INTO orders (id, total) VALUES (42, 129.90);
INSERT INTO outbox (event_type, order_id) VALUES ('OrderPlaced', 42);
COMMIT;
```

A small background job reads the outbox, publishes each event and marks it as sent.

??? question "Quick check: Why not publish first and save the order afterwards?"

    If the save fails, receivers react to an order that does not exist.

## Step 5: What happens when events arrive in the wrong order?

!!! tip "Key idea"

    Ask for order only where you need it, and only within one object.

Order 42 is placed and then cancelled. Billing may see `OrderCancelled` first. The classic EventBridge bus and SQS standard queues do not guarantee order.

| Protection | How it works | Price |
|---|---|---|
| version number | receiver ignores older versions | logic in every receiver |
| ordered delivery | one group per order, for example `order-42` | less parallel work within a group |

*Which one should you choose?* A version number is enough when only the latest state counts. Use ordered delivery when every step counts.

```python title="Receiver: ignore an older version"
def is_new(stored_version, event_version):
    return event_version > stored_version

print(is_new(2, 1))  # late OrderPlaced: False
print(is_new(2, 3))  # newer event: True
```

First-in-first-out (FIFO) queues keep the order within a message group. The newer custom event bus offers ordered delivery per event group.

??? question "Quick check: Why use one group per order and not one group for all orders?"

    Orders do not depend on each other. One group for all would force them into a single line and slow everything down.

## Putting it together

```mermaid
flowchart TD
    O[Order and outbox<br/>one transaction] --> P[Publisher job]
    P --> B[Event bus]
    B --> Q[Billing queue]
    Q --> I[Idempotent worker]
    Q -->|5 failures| D[Dead-letter queue]
    class O caller
    class P,B,Q infra
    class I service
    class D fail
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Where is each failure handled?* Loss at the outbox, downtime at the queue, duplicates at the worker, broken messages at the dead-letter queue.

**You can now:**

- predict which events match a pattern
- explain how a message survives a crash
- make a receiver safe against duplicates
- explain which gap the outbox closes
- choose between a version number and ordered delivery

## Check your understanding

??? question "1. An `OrderPlaced` event has total 80. Billing's pattern asks for more than 100. What happens?"

    The bus does not send it to billing. Order Service sees no error.

??? question "2. A worker creates the invoice and crashes before it deletes the message. What happens next?"

    The message becomes visible again after the timeout. The second worker finds the existing invoice and ignores the duplicate.

??? question "3. Spot the mistake: 'We use SQS, so every order gets exactly one invoice.'"

    SQS can deliver a message more than once. The worker must be idempotent.

??? question "4. An order exists, but no receiver ever heard about it. Which part is missing?"

    Probably the outbox. The service crashed after the save and before the publish.

??? question "5. A stock display receives version 7 and then version 6. What should it do?"

    Ignore version 6. Only the latest state counts, so a version number is enough.

??? question "6. Twelve messages wait in the dead-letter queue. What do you do first?"

    Read one message and find the cause. Repair it, then send the messages back to the billing queue.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next level: [Decide](../03-decide/index.md): choose a solution for six scenarios.

## Sources

Checked 2026-12-24. The Python examples were executed with SQLite. The AWS settings were not deployed.

- [AWS: What is the EventBridge custom event bus?](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-custom-bus-what-is.html)
- [AWS: default and classic event bus](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-event-bus.html)
- [AWS: SQS visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)
- [AWS Decision Guide: SQS, SNS or EventBridge](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/sns-or-sqs-or-eventbridge.html)
- [AWS Prescriptive Guidance: transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
