# Architecture Documentation: Understand

## What it is

A new colleague or an AI agent wants to change your system. Both need a map first. Which parts exist? What talks to what? What must not break? Architecture documentation answers these questions with short text and a few pictures. You do not need to invent the form. Two free and widely known aids give you an outline and a way to draw.

!!! tip "Key idea"

    Use a known outline for the text and a known zoom scale for the pictures. Readers then find things quickly.

## Overview

You combine an outline, a drawing method and a drawing tool.

```mermaid
flowchart TD
    A[arc42:<br/>outline] --> D[Your document]
    C[C4:<br/>zoom levels] --> D
    M[Mermaid or PlantUML:<br/>drawing as text] --> D
    class A,C authority
    class M infra
    class D ok
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*What does each aid give you?* The outline orders the content. The zoom levels order the pictures. The tool stores pictures as text.

**Your path through this lesson** (25 minutes, no installation needed)

1. How do you draw a system without chaos? (6 min)
2. Which chapters does your document need? (5 min)
3. How do you store diagrams as text? (5 min)
4. What does a C4 deployment diagram show? (5 min)
5. How do you keep the document small and true? (4 min)

You need nothing beyond general software development.

**Example used in this lesson:** the *Order Service* of a fictional online shop. A *web shop* calls it. It tells a *Mail Service* about new orders.

## Step 1: How do you draw a system without chaos?

!!! tip "Key idea"

    Draw one zoom level per picture. Start far away, and zoom in only where it helps.

Many architecture pictures mix companies, servers and classes. Nobody knows what a box means. C4 separates the levels like a map: country, city, street.

!!! note "Definition: C4 model"

    The C4 model describes a system at four zoom levels: system context, container, component and code.

!!! note "Definition: Container (C4)"

    A container is an application or a data store that must run for the system to work. **Example:** a web app or a database. It does not mean Docker.

| Zoom level | Shows | In the shop |
|---|---|---|
| 1 System context | your system, users, neighbors | shop, customer, mail provider |
| 2 Container | apps and data stores | Order Service, order database |
| 3 Component | parts inside one container | order rules, payment client |
| 4 Code | classes | rarely needed |

*What does each level show?* The C4 authors recommend levels 1 and 2 for most teams.

??? question "Quick check: Does the class `OrderValidator` belong in the system context picture?"

    No. It is code, level 4. The system context shows only your system, its users and its neighbors.

## Step 2: Which chapters does your document need?

!!! tip "Key idea"

    arc42 offers twelve chapters. Fill only those that help a reader, and leave out the rest.

!!! note "Definition: arc42"

    arc42 is a free outline for architecture documents. Its twelve chapters go from goals to a glossary, and you may adapt them.

Start with five chapters. They answer the first questions of every new reader.

| Chapter | Question | Content for the shop |
|---|---|---|
| 1 Goals | What matters most? | confirmation within 60 s |
| 3 Context | Who are the neighbors? | C4 level 1 |
| 5 Building blocks | Which parts exist? | C4 level 2 |
| 6 Runtime | What happens in a key flow? | sequence "new order" |
| 9 Decisions | Why this way? | links to decision records |

*Where does a picture belong?* Context goes to chapter 3, containers to chapter 5.

Add chapter 7 when the place where the system runs matters. [Step 4](#step-4-what-does-a-c4-deployment-diagram-show) shows its picture. Add chapter 11 when you know risks.

??? question "Quick check: Where do you describe the steps from order to mail?"

    In chapter 6, the runtime view. A sequence diagram fits well.

## Step 3: How do you store diagrams as text?

!!! tip "Key idea"

    A diagram written as text can be reviewed, compared and changed like code.

An image file hides its changes. A text diagram shows them line by line. An AI agent can also read and update it.

!!! note "Definition: Mermaid"

    Mermaid is a text format for diagrams. Platforms such as GitHub show it directly as a picture inside Markdown.

```text title="Mermaid source: C4 level 2 as a simple flowchart"
flowchart TD
    W[Web shop] -->|HTTPS| O[Order Service]
    O -->|stores| D[(Order database)]
    O -->|orders.created| M[Mail Service]
```

```mermaid
flowchart TD
    W[Web shop] -->|HTTPS| O[Order Service]
    O -->|stores| D[(Order database)]
    O -->|orders.created| M[Mail Service]
```

*Which containers work together?* This picture comes from the four lines above. Each arrow names what flows.

PlantUML is the older alternative. Its C4 extension offers ready shapes:

```text title="PlantUML source: the same picture with C4 shapes (not rendered here)"
@startuml
!include <C4/C4_Container>
Container(w, "Web shop", "Web app")
Container(o, "Order Service", "Python")
ContainerDb(d, "Order database", "PostgreSQL")
Container(m, "Mail Service", "Python")
Rel(w, o, "sends orders", "HTTPS")
Rel(o, d, "stores")
Rel(o, m, "orders.created")
@enduml
```

| Choose | When |
|---|---|
| Mermaid | pictures should appear in GitHub without extra steps |
| PlantUML | you need formal C4 shapes or more diagram types |

*Which tool fits?* PlantUML usually needs an extra program or server that creates the picture.

??? question "Quick check: Why is a diagram as text better for a review than a PNG file?"

    The reviewer sees exactly which line changed. A PNG shows only a new picture.

<a id="step-4-where-does-the-system-run"></a>

## Step 4: What does a C4 deployment diagram show?

!!! tip "Key idea"

    A deployment diagram shows on which infrastructure your containers run, for one environment.

The container picture shows which applications exist. It does not show how many copies run, or where. This matters when a server fails, when load grows, or when you plan costs.

!!! note "Definition: C4 deployment diagram"

    A C4 deployment diagram places the containers from level 2 on real infrastructure. It describes one environment, for example production.

!!! note "Definition: Deployment node"

    A deployment node is a place where a container runs. **Example:** a server, a cloud service or a cluster. Nodes can lie inside each other.

```mermaid
flowchart TD
    L[Load balancer]
    subgraph C[Container cluster]
        O1[Order Service<br/>copy 1]
        O2[Order Service<br/>copy 2]
    end
    subgraph S[Database server]
        D[(Order database)]
    end
    L -->|HTTPS| O1
    L -->|HTTPS| O2
    C -->|stores orders| S
    class L infra
    class O1,O2,D service
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#172b46
```

*Where does each part run in production?* The large boxes are deployment nodes. The load balancer only supports the system, so C4 calls it an infrastructure node.

The picture answers a question that level 2 cannot answer. One copy of the Order Service may fail. The database exists only once, so its failure stops all orders.

| Environment | Order Service | Database |
|---|---|---|
| Production | 2 copies in a cluster | own server |
| Test | 1 copy in a cluster | small shared server |
| Laptop | 1 copy in Docker | in Docker |

*Why one picture per environment?* The containers stay the same, but their number and place change.

This diagram is not a fifth zoom level. C4 lists it as a supporting diagram. In arc42 it belongs to chapter 7.

??? info "Optional: the same picture on AWS"

    The cluster can be Amazon ECS, the database server Amazon RDS and the load balancer an Application Load Balancer. AWS icons are allowed, but explain each one in a legend.

??? question "Quick check: The team adds a third copy of the Order Service in production. Which picture changes?"

    Only the deployment diagram for production. The container picture stays the same, because no new application exists.

## Step 5: How do you keep the document small and true?

!!! tip "Key idea"

    Document what changes slowly. Leave fast details to the code, and change both in one review.

| Content | Changes | Document it? |
|---|---|---|
| Neighbor systems | rarely | yes |
| Main parts and their tasks | sometimes | yes |
| Classes and functions | daily | no |
| Reasons for decisions | never, they get replaced | yes, as records |

*What belongs in the document?* Slow facts that a reader needs for safe changes.

Store the document in the repository. A pull request that adds a container also changes the picture.

!!! warning "A wrong map is worse than no map"

    Readers and agents trust the picture. Delete a chapter that nobody maintains.

??? question "Quick check: A team adds a cache next to the Order Service. Which picture changes?"

    The container picture, level 2. The cache is a new data store that must run.

## Putting it together

This is a complete small start for the shop:

```text title="Folder: docs/architecture (a small arc42 document)"
docs/architecture/
  01-goals.md             three quality goals
  03-context.md           C4 level 1
  05-building-blocks.md   C4 level 2
  06-runtime.md           sequence: new order
  09-decisions.md         links to docs/adr/
```

```mermaid
sequenceDiagram
    participant W as Web shop
    participant O as Order Service
    participant M as Mail Service
    W->>O: new order
    O->>O: store order 42
    O-->>W: 201 Order created
    O->>M: orders.created (42)
```

*What does chapter 6 add?* The container picture shows the parts. This picture shows their order in time.

**You can now:**

- place a box on the right C4 zoom level
- choose the first five arc42 chapters
- write a container picture as text
- show where the containers run in one environment
- decide what to leave out

## Check your understanding

??? question "1. How do arc42 and C4 work together?"

    arc42 orders the text in chapters. C4 supplies the pictures, mainly for chapters 3 and 5.

??? question "2. What is a container in C4?"

    An application or a data store that must run for the system to work. It does not mean Docker.

??? question "3. Spot the mistake: one picture shows the customer, the Order Service and the class `OrderValidator`."

    It mixes zoom levels 1, 2 and 4. Use separate pictures.

??? question "4. Predict: a team documents every class by hand. What happens?"

    Classes change daily, so the text is soon wrong. Readers then lose trust in the whole document.

??? question "5. Why do text diagrams help an AI agent?"

    The agent can read the parts and arrows as text. It can also update them together with the code.

??? question "6. Transfer: you describe a phone app with a cloud service. Which two pictures do you draw first?"

    The system context with users and neighbors. Then the containers: the app, the cloud service and its data store.

??? question "7. The container picture shows one Order Service. The deployment diagram shows two. Is one of them wrong?"

    No. The container picture shows that the application exists. The deployment diagram shows how many copies run in one environment.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: [Decision records](../../../decision-records/index.md) fill chapter 9.
- All twelve chapters: [topic page](../../index.md).

## Sources

Checked 2026-12-27. The PlantUML example was not rendered.

- [arc42 overview of the twelve sections](https://arc42.org/overview)
- [C4 model: diagrams](https://c4model.com/diagrams) and [container](https://c4model.com/abstractions/container)
- [C4 model: deployment diagram](https://c4model.com/diagrams/deployment)
- [Mermaid: C4 diagrams](https://mermaid.js.org/syntax/c4.html)
- [C4-PlantUML](https://github.com/plantuml-stdlib/C4-PlantUML)
