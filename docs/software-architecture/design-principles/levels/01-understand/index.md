# Architecture design principles: Understand

## What it is

A design principle is a rule of thumb for architecture decisions. It does not prescribe a product. It names a goal, such as "one failure should not stop unrelated work". This lesson covers six principles that appear in almost every backend system. You learn each one with the same small online shop, see what it fixes and what it costs.

!!! tip "Key idea"

    Every principle solves a specific problem and adds a cost, so apply it only when the problem is real.

## Overview

```mermaid
flowchart TD
    S[1. Keep it simple] --> R[2. Separate<br/>responsibilities]
    R --> C[3. Couple loosely]
    C --> F[4. Isolate failures]
    F --> I[5. Make retries safe]
    I --> H[6. Scale with<br/>stateless instances]
```

*In which order do the principles appear?* Each step solves a problem that the growing shop meets next.

**Your path through this lesson** (40 minutes, no installation needed)

1. Why start simple? (5 min)
2. Why separate responsibilities? (6 min)
3. Why couple loosely? (6 min)
4. What if a dependency fails? (8 min)
5. How do retries stay safe? (7 min)
6. How do you add capacity? (8 min)

You need general software development knowledge. **Example used in this lesson:** a fictional Order Service. A customer places order 42 for EUR 40, and the service sends a confirmation email.

## Step 1: Why start simple?

!!! tip "Key idea"

    Choose the simplest design that meets today's requirements, because every extra part can fail and must be run.

!!! note "Definition: KISS"

    KISS means Keep It Simple: choose the simplest design that meets the current requirements.

The first Order Service handles ten orders per day. One application validates the order and stores it.

```mermaid
flowchart LR
    C[Client] -->|create order| A[Order Service]
    A -->|save order 42| D[(Database)]
```

*What does the simplest design look like?* One application and one database.

| | One application | Five small services |
|---|---|---|
| deployments | 1 | 5 |
| network calls per order | 1 (database) | 5 |
| things to monitor | 2 | 6 |

*What does splitting cost?* Every extra service adds calls that can fail and parts that must be run.

!!! warning "Simple is not careless"

    Simplicity never justifies skipping security, data protection or known growth requirements.

??? question "Quick check: Should a small application always use microservices?"

    No. Each separate service has an operating cost. Split only when a requirement justifies it.

## Step 2: Why separate responsibilities?

!!! tip "Key idea"

    Group code that changes for the same reason, and separate code that changes for different reasons.

!!! note "Definition: Separation of concerns"

    Separation of concerns keeps different responsibilities apart, so each can be understood and changed alone.

!!! note "Definition: Cohesion"

    Cohesion is how closely the parts of a module belong together. High cohesion means one clear purpose.

![Before: one function handles validation, pricing, storage and email. After: a workflow calls three cohesive modules in the same application.](diagrams/responsibility-comparison.svg){ .academy-diagram }

*What changes when responsibilities are separated?* The workflow calls modules with one purpose each, inside the same application.

```python title="Python: create_order before and after separating responsibilities"
# Before: one function does everything
def create_order(req):
    validate(req); price = req.qty * 20; db.save(req, price); smtp.send(req.email)

# After: the workflow coordinates cohesive modules
def create_order(req):
    rules.validate(req)
    order = orders.save(req, rules.price(req))
    notifications.order_confirmed(order)
```

A change to the email text now touches only `notifications`. You can test pricing without an email server.

??? question "Quick check: Do these modules need separate servers?"

    No. Separation of concerns works inside one application and one deployment.

## Step 3: Why couple loosely?

!!! tip "Key idea"

    Depend on a small interface instead of on another component's details, so you can change those details alone.

!!! note "Definition: Coupling"

    Coupling is how much one component depends on another. Loose coupling avoids unnecessary dependencies.

!!! note "Definition: Information hiding"

    Information hiding keeps internal details behind an interface. Callers use only the interface.

![Before: the workflow calls provider A directly. After: the workflow calls a notification interface, which is implemented by an adapter that calls provider A.](diagrams/coupling-comparison.svg){ .academy-diagram }

*What does the workflow depend on?* Before, on the email provider. After, only on a notification interface.

```python title="Python: notification interface and one provider adapter"
class Notifications(Protocol):
    def order_confirmed(self, order_id: int, email: str) -> None: ...

class ProviderAAdapter:                     # only this class knows provider A
    def order_confirmed(self, order_id, email):
        provider_a.send(to=email, template="confirm", data={"order": order_id})
```

To switch to provider B, you write a new adapter. In a test, an adapter that only records calls replaces the real one.

??? question "Quick check: Is loose coupling the same as asynchronous communication?"

    No. A direct call can be loosely coupled through a stable interface. A message can still depend tightly on a data format.

## Step 4: What if a dependency fails?

!!! tip "Key idea"

    Keep failures of optional work, such as email, from breaking the essential work, such as accepting the order.

The service saves order 42 and then waits for the email provider, which does not answer. After a timeout, the client sees an error, although the order exists.

!!! note "Definition: Fault isolation"

    Fault isolation limits the effect of a failure to one part of the system.

!!! note "Definition: Queue"

    A queue holds work items until a worker can process them. **Example:** a list of emails still to send.

![The client creates order 42. The order service commits the order and pending notification together and confirms acceptance. A separate worker reads the pending work; the email provider fails. Acceptance is not undone.](diagrams/fault-isolation.svg){ .academy-diagram }

*What survives an email failure?* The accepted order. A separate worker sends the email later.

The service stores the order and the pending email in one transaction:

```sql title="SQL: save order 42 and its email job in one transaction"
BEGIN;
INSERT INTO orders (id, total_eur) VALUES (42, 40);
INSERT INTO outbox (order_id, job) VALUES (42, 'send_confirmation');
COMMIT;
```

A worker reads the outbox and retries until the provider answers. If 100 jobs arrive per minute and the worker handles 80, the backlog grows by 20 per minute.

!!! warning "Only for work that may wait"

    A payment is different. Never report a payment as successful without evidence from the provider.

??? question "Quick check: Does a timeout prove that the external operation failed?"

    No. It may have succeeded, and only the response was lost.

## Step 5: How do retries stay safe?

!!! tip "Key idea"

    Give each logical request a key, so a repeated request returns the first result instead of acting twice.

!!! note "Definition: Idempotency"

    An operation is idempotent if repeating it has no further effect after the first success. An idempotency key marks one logical request; the client resends it on retry.

```mermaid
sequenceDiagram
    participant C as Client
    participant O as Order Service
    participant D as Database
    C->>O: 1. create order, key K123
    O->>D: 2. save order 42 + K123
    Note over C,O: response lost
    C->>O: 3. retry with key K123
    O->>D: 4. look up K123
    D-->>O: 5. existing order 42
    O-->>C: 6. order 42 (no order 43)
```

*Why is the retry harmless?* The service finds the key and returns the existing order.

The client sends the key in a request header. A retry sends the same request with the same key.

```http title="HTTP request: create an order with an idempotency key"
POST /orders HTTP/1.1
Idempotency-Key: K123
Content-Type: application/json

{"item": "book", "total_eur": 40}
```

The service stores each key in a table named `idempotency`. A unique index allows only one row per caller, operation and key:

```sql title="SQL (PostgreSQL): unique index on the idempotency table"
CREATE UNIQUE INDEX one_result_per_key ON idempotency (caller, operation, key);
```

The unique index stops two parallel requests with the same key from both creating an order.

??? question "Quick check: What if the customer really wants two identical orders?"

    The client uses two different keys. Identical data does not always mean the same intent.

## Step 6: How do you add capacity?

!!! tip "Key idea"

    Keep instances free of session data, then add instances, but first find out what really limits capacity.

!!! note "Definition: Stateless instance"

    A stateless instance keeps no session data in its own memory between requests. Shared storage holds that data.

!!! note "Definition: Horizontal scaling"

    Horizontal scaling adds capacity by running more instances behind a load balancer.

![Before: instance A contains cart 7, while B has no cart. After: both instances can read cart 7 from shared storage.](diagrams/stateless-comparison.svg){ .academy-diagram }

*Why can any instance serve cart 7 after the change?* The cart lives in shared storage, not in one instance's memory.

| Instances | Possible app capacity | Database limit | Real capacity |
|---|---|---|---|
| 1 | 100 req/s | 150 req/s | 100 req/s |
| 3 | 300 req/s | 150 req/s | 150 req/s |

*What does a third instance bring?* Nothing beyond 150 requests per second, because the database is the bottleneck.

??? question "Quick check: Does stateless mean the application cannot use a database?"

    No. It means a later request does not depend on data held in one particular instance.

## Putting it together

![The client uses a load balancer and two order instances. Both write orders, keys and pending work to one database. A relay sends jobs to a queue, and a worker sends confirmation email.](diagrams/combined-order-service.svg){ .academy-diagram }

*What does the shop look like with all six principles?* Orders are accepted on the top path, emails are sent on the bottom path. This is one possible end state, not a required target.

| Decision | Benefit | Cost or new risk |
|---|---|---|
| separate modules | easier changes and tests | more interfaces |
| isolate notifications and add a queue | orders succeed during email failure | delayed email, backlog, duplicates |
| idempotency keys | no duplicate orders on retry | storage and concurrency control |
| stateless instances | more capacity, replaceable instances | load on shared storage, cost |

*What does each decision cost?* Every benefit brings a new thing to design, run or pay for.

!!! info "Optional: the same shop on AWS"

    The unit [AWS mapping](aws-mapping.md) shows each step with AWS services: ECS on Fargate, RDS, SES, SQS and ECS auto scaling.

**You can now:**

- explain six principles with a problem they solve
- spot the problem in a design and propose an improvement
- name the cost of each improvement

## Check your understanding

??? question "1. An email provider fails. Which principle keeps order acceptance available?"

    Fault isolation. Separate the email work, for example with an outbox and a worker, if the business allows a delay.

??? question "2. A client retries a create-order request after a timeout. How can the service avoid a second order?"

    The client reuses an idempotency key. The service stores order and key atomically and blocks concurrent duplicates with a unique index.

??? question "3. Spot the mistake: 'We split our ten-orders-a-day shop into eight microservices to be ready for scale.'"

    It breaks KISS. Eight services add deployments, network failures and monitoring without a current requirement.

??? question "4. Predict: the database handles 150 requests per second. You go from 3 to 6 instances. What happens?"

    Capacity stays at about 150 requests per second, and the database load may get worse. Measure the bottleneck first.

??? question "5. One function validates, prices, saves and emails. Which two principles help?"

    Separation of concerns and high cohesion: split it into a workflow and focused modules.

??? question "6. Transfer: should a small Order Service use a queue and a separate notification service?"

    Only if the business needs order acceptance to survive email failures. Otherwise the extra parts and delayed delivery cost more than they bring.

## Next steps

- Practice: [Exercise: repair a failing checkout](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Optional: [AWS mapping](aws-mapping.md) of every step.
- Context: the [Order Service reference system](../../../../reference-system/index.md).

## Sources

Checked 2026-12-12. Conceptual sources; diagrams and numbers are illustrative.

- [Microsoft Azure Architecture Center: design principles](https://learn.microsoft.com/azure/architecture/guide/design-principles/)
- [Microsoft Azure Architecture Center: minimize coordination](https://learn.microsoft.com/en-us/azure/architecture/guide/design-principles/minimize-coordination)
- [AWS Prescriptive Guidance: transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
- [AWS Builders' Library: making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [PostgreSQL: unique constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
