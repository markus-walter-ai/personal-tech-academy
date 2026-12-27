# API Contracts: Understand

## What it is

When two software parts talk, both must agree on the details. Which address is called? Which fields are required? What happens after an error? An API contract writes these details in a file with a fixed structure. People can read it, and tools can check it. You meet contracts wherever different teams or companies connect their systems.

!!! tip "Key idea"

    The contract is the shared promise. Each side may change its inside, as long as it keeps the promise.

## Overview

The contract stands between the two sides. Neither side needs the code of the other.

```mermaid
flowchart TD
    C[Contract file] --> P[Provider builds<br/>the interface]
    C --> U[Consumer builds<br/>the call]
    C --> T[Tools check<br/>and document]
    class C authority
    class P service
    class U caller
    class T infra
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*Who uses the contract?* The provider, the consumer and the tools all read the same file.

- **Provider:** the part that offers the interface or sends the message.
- **Consumer:** the part that calls the interface or reads the message.
- **Tools:** programs that check, document or simulate the interface.

**Your path through this lesson** (20 minutes, no installation needed)

1. What does a contract for requests look like? (6 min)
2. How does a machine use the contract? (4 min)
3. What does a contract for messages look like? (6 min)
4. Which changes break the promise? (4 min)

You need basic knowledge of HTTP and JSON.

**Example used in this lesson:** a fictional online shop. The *web shop* sends orders to the *Order Service*. The *Mail Service* wants to know about new orders.

## Step 1: What does a contract for requests look like?

!!! tip "Key idea"

    OpenAPI lists each HTTP operation with its input and its possible answers.

!!! note "Definition: OpenAPI"

    OpenAPI is an open standard for describing HTTP interfaces in a YAML or JSON file. The file names its version, some information and the paths.

```yaml title="File: contracts/openapi.yaml (part 1, the operation)"
openapi: 3.1.0
info: { title: Order API, version: 1.0.0 }
paths:
  /orders:
    post:
      summary: Create an order
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/NewOrder' }
      responses:
        '201': { description: Order created }
        '400': { description: Invalid input }
```

```yaml title="File: contracts/openapi.yaml (part 2, the data)"
components:
  schemas:
    NewOrder:
      type: object
      required: [productId, quantity]
      properties:
        productId: { type: string }
        quantity: { type: integer, minimum: 1 }
```

| Part | Meaning |
|---|---|
| `paths` | the addresses and their operations |
| `requestBody` | what the caller must send |
| `responses` | which answers are possible |
| `components` | data structures that you can reuse |

*Where do you find what?* Start at `paths`. Follow `$ref` to the data.

??? question "Quick check: May the web shop send an order without `quantity`?"

    No. The schema lists `quantity` as required. The contract names status 400 for invalid input.

## Step 2: How does a machine use the contract?

!!! tip "Key idea"

    A tool can compare each message with the contract and name the exact mistake.

!!! note "Definition: Schema"

    A schema describes the allowed shape of data: fields, types and limits. **Example:** `quantity` is an integer of at least 1.

This check uses the `NewOrder` schema from Step 1:

```python title="Python: check two orders against the contract"
import yaml
from jsonschema import Draft202012Validator

contract = yaml.safe_load(open("contracts/openapi.yaml"))
schema = contract["components"]["schemas"]["NewOrder"]
validator = Draft202012Validator(schema)

for order in [{"productId": "p-7", "quantity": 2}, {"quantity": 0}]:
    errors = sorted(e.message for e in validator.iter_errors(order))
    print(order, "->", errors or "valid")
```

```text title="Output: one valid and one invalid order"
{'productId': 'p-7', 'quantity': 2} -> valid
{'quantity': 0} -> ["'productId' is a required property", '0 is less than the minimum of 1']
```

| Tool use | Benefit |
|---|---|
| Check requests and answers | mistakes appear in the pipeline |
| Create documentation | the text matches the interface |
| Offer a mock server | the consumer can start early |
| Create client code | less code by hand |

*What else can tools do with the file?* A mock server returns example answers before the real service exists.

!!! warning "A valid message can still be wrong"

    The schema accepts `productId: "p-999"` even if this product does not exist. Business rules need code and tests.

??? question "Quick check: Who finds the mistake in the second order: the contract or the tool?"

    The tool. The contract holds the rules, and the tool compares the order with them.

## Step 3: What does a contract for messages look like?

!!! tip "Key idea"

    AsyncAPI describes messages on named channels. The sender does not wait for an answer.

The Order Service announces each new order. It does not call the Mail Service. It sends a message, and interested parts read it.

!!! note "Definition: Channel"

    A channel is a named place through which messages travel. **Example:** `orders.created`. Depending on the system, it is called a topic or a queue.

!!! note "Definition: AsyncAPI"

    AsyncAPI is an open standard for describing message-based interfaces. It lists channels, messages and operations.

```yaml title="File: contracts/asyncapi.yaml (Order Service)"
asyncapi: 3.1.0
info: { title: Order Events, version: 1.0.0 }
channels:
  orderCreated:
    address: orders.created
    messages:
      orderCreated:
        payload:
          type: object
          required: [orderId]
          properties: { orderId: { type: string } }
operations:
  announceOrder:
    action: send
    channel: { $ref: '#/channels/orderCreated' }
```

```mermaid
flowchart TD
    O[Order Service] -->|send| C[orders.created]
    C -->|receive| M[Mail Service]
    class O,M service
    class C infra
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*From whose view is the file written?* From the view of the described application. Here the Order Service sends. A file for the Mail Service would say `receive`.

??? question "Quick check: What does `action: send` mean in this file?"

    The Order Service, which the file describes, sends messages to the channel.

## Step 4: Which changes break the promise?

!!! tip "Key idea"

    You may add optional things. Removing, renaming or newly requiring things breaks existing consumers.

!!! note "Definition: Breaking change"

    A breaking change makes a consumer fail although the consumer did not change.

| Change to the Order API | Breaks the web shop? |
|---|---|
| New optional request field `note` | no |
| New required request field `country` | yes |
| `productId` renamed to `sku` | yes |
| New path `/orders/{id}/cancel` | no |

*Which change is safe?* Ask: does yesterday's request still work today?

For a breaking change, offer the new version next to the old one. Remove the old one when nobody uses it.

??? question "Quick check: The Order Service moves to another database. Is that a breaking change?"

    No. The contract stays the same, so the web shop notices nothing.

## Putting it together

```mermaid
sequenceDiagram
    participant W as Web shop
    participant O as Order Service
    participant M as Mail Service
    W->>O: POST /orders (OpenAPI)
    O-->>W: 201 Order created
    O->>M: orders.created (AsyncAPI)
    M->>M: send confirmation mail
```

*Which contract covers which part?* OpenAPI covers the first two arrows. AsyncAPI covers the message on the channel.

??? info "Optional: OpenAPI and Amazon API Gateway"

    Amazon API Gateway is an AWS service that receives HTTP requests for your services. Its HTTP APIs can be created from an OpenAPI 3.0 file. They ignore the request schema, so your service must still check the input. The file above uses version 3.1 and would first need version 3.0.

**You can now:**

- read a small OpenAPI and a small AsyncAPI file
- explain what a tool can check with a contract, and what it cannot
- decide whether a change breaks existing consumers

## Check your understanding

??? question "1. What is the main difference between OpenAPI and AsyncAPI?"

    OpenAPI describes HTTP requests with answers. AsyncAPI describes messages on channels.

??? question "2. Why can two teams work at the same time with a contract?"

    The consumer builds against the file or a mock server. It does not wait for the finished service.

??? question "3. Predict: the web shop sends `quantity: 0`. What does the check report?"

    The value 0 is less than the minimum of 1, so the order is invalid.

??? question "4. Spot the mistake: 'The message fits the schema, so the order is correct.'"

    The schema checks only the shape. The product may not exist, or the customer may be blocked.

??? question "5. You add a required field to a request. Why does this break consumers?"

    Existing consumers do not send the field. Their requests become invalid although they changed nothing.

??? question "6. Transfer: a new Billing Service also needs new orders. What changes in the Order Service?"

    Nothing. The Billing Service receives from the same channel and uses the same contract.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- When to use events: [Event-driven architecture](../../../../event-driven-architecture/index.md)
- Next: [Architecture documentation](../../../architecture-documentation/index.md) shows the whole system.

## Sources

Checked 2026-12-27. The Python check was executed with the files shown. Both contract files were validated.

- [OpenAPI Initiative: introduction](https://learn.openapis.org/introduction.html) and [structure](https://learn.openapis.org/specification/structure.html)
- [AsyncAPI: document structure](https://www.asyncapi.com/docs/concepts/asyncapi-document/structure)
- [Amazon API Gateway: OpenAPI for HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-open-api.html)
