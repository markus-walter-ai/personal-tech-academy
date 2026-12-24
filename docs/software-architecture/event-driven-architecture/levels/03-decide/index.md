# Event-Driven Architecture: Decide

## What you will decide

You will choose how services work together in six different scenarios. The options are a direct call, a queue, an event bus, a stream, a workflow, or no distribution at all. Each scenario shows the situation, the architecture, the reason and the rejected options.

!!! tip "Key idea"

    Do not ask "Are events better?" Ask who needs the answer, how many react, and what must happen on failure.

## Overview

```mermaid
flowchart TD
    A{Answer needed now?} -->|yes| D[Direct call]
    A -->|no| B{Who reacts, and how?}
    B -->|one receiver| Q[Queue]
    B -->|several receivers| E[Event bus]
    B -->|continuous data| S[Stream]
    B -->|fixed steps with undo| W[Workflow]
    class D,Q,E,S,W service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Which question comes first?* Whether the caller must wait. After that, the kind of reaction decides.

**Your path through this lesson** (45 minutes, no installation needed)

1. Scenario: the customer waits for a payment result (7 min)
2. Scenario: slow invoices at peak time (7 min)
3. Scenario: four teams react to one order (8 min)
4. Scenario: 10,000 vehicles send positions (7 min)
5. Scenario: a trip with flight, hotel and payment (8 min)
6. Scenario: a small internal tool (8 min)

You need [Level 2](../02-trace/index.md). All companies and numbers below are examples.

## Step 1: How do you answer a customer who waits for a payment result?

!!! tip "Key idea"

    If the caller cannot continue without the answer, use a direct call with a time limit.

**Situation:** A customer clicks "Pay". The page must show "approved" or "declined" within two seconds.

```mermaid
flowchart LR
    C[Checkout] -->|request, 2 s limit| P[Payment Service]
    P -->|approved or declined| C
    class C caller
    class P service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
```

*Why only two boxes?* There is one question, one receiver and one answer.

| Option | Decision | Reason |
|---|---|---|
| direct call | **chosen** | the answer comes back on the same path |
| queue | rejected | checkout needs a second path for the answer |
| event bus | rejected | nobody else must react before the answer |

**Price:** If Payment Service is down, the customer cannot pay. Show a clear message and allow a safe retry with an idempotency key.

**What would change the decision?** The business accepts "We will confirm your payment by email". Then a queue fits.

??? question "Quick check: The call reaches the two-second limit. Is the payment declined?"

    Unknown. The payment may have worked. Ask for the status or retry with the same idempotency key.

## Step 2: How do you survive slow work at peak time?

!!! tip "Key idea"

    One receiver, slow work and load peaks: put a queue in between.

**Situation:** The shop creates one PDF invoice per order. In a sale, 600 orders arrive per minute. The workers can create 200 invoices per minute.

```mermaid
flowchart LR
    O[Order Service] -->|CreateInvoice| Q[SQS queue]
    Q --> W[Invoice workers]
    Q -->|failed| D[Dead-letter queue]
    class O caller
    class Q infra
    class W service
    class D fail
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Where does the peak go?* Into the queue. After ten minutes, 4,000 jobs wait. Without new orders, the workers need 20 minutes to catch up.

| Option | Decision | Reason |
|---|---|---|
| queue | **chosen** | stores the peak, and one receiver is enough |
| direct call | rejected | overloads the workers and blocks the order |
| event bus alone | rejected | distributes messages but does not store a work backlog |

**Price:** Invoices arrive later at peak time. You must watch the age of the oldest message.

**What would change the decision?** A second team also needs the information. Then publish an event and keep this queue behind the bus.

??? question "Quick check: Orders stay at 600 per minute all day. Does the queue solve the problem?"

    No. The backlog grows by 400 jobs every minute. You need more workers.

## Step 3: How do four teams react to one order?

!!! tip "Key idea"

    Several independent receivers for one fact: use an event bus, with one queue per receiver.

**Situation:** Warehouse, billing, loyalty points and analytics react to each order. Four teams own these services. A fraud check will follow next quarter.

```mermaid
flowchart TD
    O[Order Service] -->|OrderPlaced| B[EventBridge bus]
    B --> W[Queue +<br/>Warehouse]
    B --> I[Queue +<br/>Billing]
    B --> L[Queue +<br/>Loyalty]
    B --> A[Queue +<br/>Analytics]
    B -->|later| F[Queue +<br/>Fraud check]
    class O caller
    class B infra
    class W,I,L,A,F service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*What does each queue protect?* Its own team. If loyalty is down, the other three continue.

| Option | Decision | Reason |
|---|---|---|
| event bus with queues | **chosen** | teams join and fail independently |
| four direct calls | rejected | every new team changes Order Service |
| one shared queue | rejected | each message reaches only one receiver |
| Simple Notification Service (SNS) topic with queues | close second | enough for a simple broadcast; the bus filters by more fields |

With direct calls, the order also depends on every receiver. Four services with 99.9% availability each give about 99.6% together.

**Price:** You need shared event formats, idempotent receivers and tracing across services.

**What would change the decision?** One team owns everything and no new receivers are planned. Then plain function calls are simpler.

??? question "Quick check: Why does analytics get its own queue, although it is not critical?"

    So that it can fail or be slow without affecting the others, and still catch up later.

## Step 4: How do you handle data from 10,000 vehicles?

!!! tip "Key idea"

    A continuous flow that several readers use, and read again, belongs in a stream.

!!! note "Definition: Stream"

    A stream stores records in order for a set time. Reading does not remove them. **Example:** all vehicle positions of the last seven days.

!!! note "Definition: Partition key"

    A partition key decides which part of the stream stores a record. **Example:** `vehicleId` keeps the records of one vehicle together.

**Situation:** 10,000 vehicles send their position every five seconds. That is 2,000 records per second. A live map and a battery analysis read them. The analysis sometimes recalculates the last seven days.

```mermaid
flowchart TD
    V[10,000 vehicles] -->|key: vehicleId| K[Kinesis stream<br/>7 days]
    K --> M[Live map]
    K --> A[Battery analysis]
    A -->|read again| K
    class V caller
    class K infra
    class M,A service
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*Why can both readers use the same data?* Each reader keeps its own position. Reading does not delete anything.

| Option | Decision | Reason |
|---|---|---|
| stream | **chosen** | order per vehicle, several readers, read again |
| queue | rejected | a processed message is deleted |
| event bus | rejected | built for routing single business events, not dense measurement data |

**Price:** You must plan capacity and choose a good key. One very active key can overload its part.

**What would change the decision?** Only rare facts matter, such as `BatteryLow`. Then send those as events to a bus.

??? question "Quick check: Why is `country` a poor partition key here?"

    Most vehicles may be in one country. Their records would overload one part of the stream.

## Step 5: How do you undo a half-finished trip booking?

!!! tip "Key idea"

    Fixed steps that must be undone on failure need one place that controls the process.

!!! note "Definition: Saga"

    A saga is a chain of local steps, each with an action that undoes it. **Example:** "book flight" and "cancel flight".

**Situation:** A customer books a flight, a hotel and pays. If the payment fails, both bookings must be cancelled. Support must see where each booking stands.

```mermaid
flowchart TD
    F[1 Book flight] --> H[2 Book hotel]
    H --> P[3 Take payment]
    P -->|ok| C[Confirmed]
    P -->|fails| UH[Cancel hotel]
    UH --> UF[Cancel flight]
    class F,H,P service
    class C ok
    class UH,UF fail
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Who controls this process?* One AWS Step Functions workflow. It starts every step and also the undo steps.

| Option | Decision | Reason |
|---|---|---|
| workflow | **chosen** | the process and its state are visible in one place |
| events between services | rejected | works for few steps, but nobody sees the whole process |
| one database transaction | rejected | flight, hotel and payment use separate systems |

**Price:** The workflow knows all participants. An undo step can also fail, so it needs retries and an alarm.

**What would change the decision?** Two simple steps without undo. Then events between the services are enough.

??? question "Quick check: The trip is confirmed. How do marketing and analytics learn about it?"

    The workflow publishes `TripBooked` at the end. Workflow and events work well together.

## Step 6: When is no messaging the best answer?

!!! tip "Key idea"

    One small team and one application: a function call is the best integration.

**Situation:** Three developers build a tool for vacation requests. It has 200 users. An approved request updates a calendar table and sends an email.

```mermaid
flowchart LR
    A[Approve request] --> C[Calendar module]
    A --> M[Email module]
    C --> D[(One database)]
    class A caller
    class C,M service
    class D infra
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*Where is the bus?* There is none. Modules in one application call each other.

| Option | Decision | Reason |
|---|---|---|
| modules in one application | **chosen** | easy to read, test and debug |
| event bus with services | rejected | more parts to run, with no team that needs independence |
| queue for email only | later | useful when a slow mail server delays users |

**Price:** All modules are deployed together. Clear module borders keep a later split possible.

**What would change the decision?** Other teams want to react to approvals. Then publish `VacationApproved`.

??? question "Quick check: A colleague wants events 'to be ready for the future'. What do you answer?"

    Keep clean module borders now. Add an event when a second team really needs it.

## Putting it together

| Scenario | Solution | Deciding reason |
|---|---|---|
| 1 Payment result | direct call | the customer waits |
| 2 Invoices at peak | queue | one receiver, load peak |
| 3 Four teams, one order | event bus with queues | independent receivers |
| 4 Vehicle positions | stream | continuous data, read again |
| 5 Trip booking | workflow | fixed steps with undo |
| 6 Vacation tool | function calls | one team, small system |

*What is the pattern?* The deciding reason comes from the situation, never from the technology.

Real systems combine these solutions. A shop can take payment with a direct call, publish `OrderPlaced`, and create invoices from a queue.

```markdown title="Example decision record: reactions to a new order"
Context: four teams react to each order; a fifth follows next quarter.
Decision: publish OrderPlaced to an event bus; one queue per team.
Options considered: direct calls; one shared queue; SNS topic.
Consequences: teams release independently; data is correct after a delay.
Required: outbox, idempotent receivers, dead-letter queues, tracing.
Revisit when: one team owns all receivers, or strict global order is needed.
```

**You can now:**

- choose a solution from the situation
- explain why you rejected the other options
- name the price of your choice
- say what would change your decision

## Check your understanding

??? question "1. Users upload photos to Amazon S3. Each photo needs one thumbnail, and uploads come in bursts. What do you choose?"

    A queue. S3 can report new objects to SQS directly. One receiver and bursts are the deciding reasons.

??? question "2. The photo from question 1 must now also be scanned and added to a search index by other teams. What changes?"

    Put an event bus in front. S3 can send its events to EventBridge. Each team gets its own queue.

??? question "3. An app shows the current delivery address before the customer confirms. Event or direct call?"

    Direct call. The customer needs the current value now.

??? question "4. Opening a bank account needs an identity check, a contract and a card, with cancellation on failure. What do you choose?"

    A workflow. It has fixed steps, undo actions and a state that support must see.

??? question "5. Spot the mistake: 'We send all machine sensor values through SQS, and three teams read the same queue.'"

    Each message reaches one reader and is then deleted. Three readers of continuous data need a stream.

??? question "6. A team replaces one direct call with an event and then waits for an answer event. What do you ask?"

    Does the caller really need the answer now? If yes, the direct call was simpler.

??? question "7. Name three questions that you ask before you choose."

    Who needs the answer now? How many react? What must happen on failure?

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Related: [AWS mapping of the design principles](../../../design-principles/levels/01-understand/aws-mapping.md) shows a queue and an outbox in the Order Service.

## Sources

Checked 2026-12-24. The decisions are the author's reasoning, based on the service properties below.

- [AWS Decision Guide: SQS, SNS or EventBridge](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/sns-or-sqs-or-eventbridge.html)
- [AWS Decision Guide: application integration](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/application-integration-on-aws-how-to-choose.html)
- [AWS: Kinesis retention period](https://docs.aws.amazon.com/streams/latest/dev/kinesis-extended-retention.html)
- [AWS Prescriptive Guidance: saga orchestration](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-orchestration.html)
- [AWS Prescriptive Guidance: saga choreography](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-choreography.html)
- [AWS: S3 event messages in EventBridge](https://docs.aws.amazon.com/AmazonS3/latest/userguide/ev-events.html)
