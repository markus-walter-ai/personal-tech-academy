# Specs and Knowledge for AI Agents: Understand

## What it is

Software teams carry a lot of knowledge that is not in the code. Examples are product rules, limits and the reasons behind a design. Experienced colleagues remember it. An AI program that changes code cannot. It starts each task with only the text it can read. So the team writes this knowledge down in short files and stores them with the code.

!!! tip "Key idea"

    An agent can follow only the knowledge it can find. Write the important facts down once and make them easy to find.

## Overview

A task passes through three things: an entry file, the knowledge files and the code.

```mermaid
flowchart TD
    T[Task] --> E[Entry file:<br/>where to look]
    E --> K[Knowledge files:<br/>what, how, why]
    K --> C[Code change]
    C --> P[Automatic checks]
    class T caller
    class E,K authority
    class C service
    class P ok
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*How does knowledge reach the code change?* The entry file points to the right knowledge. The checks show whether the change respects it.

**Your path through this lesson** (20 minutes, no installation needed)

1. Why is the code not enough? (5 min)
2. Which four kinds of knowledge do you write down? (5 min)
3. How does an agent find the right file? (5 min)
4. How do product and component knowledge connect? (5 min)

You need nothing beyond general software development.

**Example used in this lesson:** a fictional online shop. The *Order Service* accepts orders. The *Mail Service* sends the confirmation mail.

## Step 1: Why is the code not enough?

!!! tip "Key idea"

    Code shows what the system does today. It does not show what it must do, or why.

!!! note "Definition: Coding agent"

    A coding agent is a program with an AI model. It reads files, changes code and runs commands to complete a task.

You ask a coding agent to make the Order Service simpler. It finds this line and sees no reason for it.

```python title="Python: a limit without its reason"
MAX_ITEMS = 100  # orders above this are rejected
```

The agent removes the limit, and all tests still pass. But the warehouse system cannot process longer orders. Nobody wrote that down, so the agent could not know it.

| Question | Can the code answer it? |
|---|---|
| What happens to an order with 101 items? | yes |
| Why is the limit 100? | no |
| How fast must the answer arrive? | no |
| Which other systems depend on this? | only in part |

*What is missing in the code?* Reasons, targets and effects on other systems.

??? question "Quick check: Why did the tests not stop the wrong change?"

    No test and no document described the limit as a requirement. The agent saw only a number.

## Step 2: Which four kinds of knowledge do you write down?

!!! tip "Key idea"

    Write down what to build, how the parts talk, how the system is built, and why.

!!! note "Definition: Specification (spec)"

    A specification describes what a system must do and which limits apply. It does not describe the code. **Example:** "The Order Service shall reject orders with more than 100 items."

| Kind | Example in the shop |
|---|---|
| Specification | Orders have at most 100 items. |
| Contract | `POST /orders` needs a `productId`. |
| Architecture document | The Order Service sends events to the Mail Service. |
| Decision record | We use events, because mail may be slow. |

*Which kind fits which fact?* Ask whether the fact says what, how the parts talk, how it is built, or why.

Each fact has one home. If two files state the limit, one of them will soon be wrong.

??? question "Quick check: 'We chose DynamoDB because the team already runs it.' Which kind is this?"

    A decision record. The sentence gives the reason for a choice.

## Step 3: How does an agent find the right file?

!!! tip "Key idea"

    A short entry file tells the agent where the knowledge is. It does not contain all of it.

!!! note "Definition: AGENTS.md"

    `AGENTS.md` is an open Markdown format for instructions to coding agents. It has no required fields. Agents read the file that is nearest to the code they change.

```markdown title="File: order-service/AGENTS.md"
# Order Service
- Test: `make test`
- Requirements: `specs/`. Read them before you change behavior.
- Contracts: `contracts/openapi.yaml`
- Decisions: `docs/adr/`. Do not contradict an accepted decision.
```

```mermaid
flowchart TD
    A[AGENTS.md] --> S[specs/]
    A --> C[contracts/]
    A --> D[docs/adr/]
    class A authority
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
```

*Where does the entry file lead?* It points to three folders. The agent opens only what the task needs.

!!! warning "Longer is not better"

    The agent reads the entry file in every task. Long text costs space and hides the important lines.

??? question "Quick check: Should you copy all requirements into AGENTS.md?"

    No. Link the folder. A copy becomes outdated and fills the agent's limited reading space.

## Step 4: How do product and component knowledge connect?

!!! tip "Key idea"

    Give each requirement an ID. The component names the product requirement that it helps to fulfill.

Some requirements concern the whole product. Others concern one component. Do not copy the product text into each component. Link it by ID.

!!! note "Definition: Traceability"

    Traceability means you can follow a requirement to the parts and tests that fulfill it, and back.

```markdown title="Two files: a product requirement and one component's part"
PROD-042: The customer receives an order confirmation within 60 seconds.

ORD-007: The Order Service shall publish `orders.created`
within 1 second after it accepts an order.
Fulfills: PROD-042
```

| ID | Owner | Time budget |
|---|---|---|
| PROD-042 | product team | 60 s in total |
| ORD-007 | Order Service | 1 s |
| MAIL-003 | Mail Service | 30 s |

*Who does which part?* Both services share the total time. The rest is reserve for the mail provider.

??? question "Quick check: PROD-042 changes to 20 seconds. How do you find the affected components?"

    Search for `Fulfills: PROD-042`. You find ORD-007 and MAIL-003. The Mail Service budget of 30 seconds no longer fits.

## Putting it together

```mermaid
sequenceDiagram
    participant D as Developer
    participant A as Coding agent
    participant K as Knowledge files
    D->>A: Raise the item limit to 200
    A->>K: read AGENTS.md, then specs
    K-->>A: limit 100, reason: warehouse
    A-->>D: conflict with a requirement
    D->>K: change the requirement first
    A->>A: change code, run checks
    A-->>D: all checks pass
```

*What changes with written knowledge?* The agent finds the conflict before it changes the code. A person decides.

**You can now:**

- explain why code alone is not enough for an agent
- sort a fact into one of four kinds of knowledge
- write a short `AGENTS.md` that points to the right files
- connect a component requirement to a product requirement

## Check your understanding

??? question "1. Name two facts that an agent cannot learn from the code."

    The reason for a design, and a target such as the maximum response time.

??? question "2. What is the difference between a specification and a decision record?"

    A specification says what the system must do. A decision record says why the team chose one solution.

??? question "3. Predict: a team keeps the item limit in the spec and in a wiki. What happens after a year?"

    One of them is outdated. A reader or an agent may follow the wrong one.

??? question "4. Spot the mistake: 'Our AGENTS.md has 3,000 lines, so the agent knows everything.'"

    The agent must read it in every task, and important lines get lost. Keep it short and link to files.

??? question "5. Why does ORD-007 name PROD-042?"

    The ID links the component's part to the product goal. When the goal changes, you find all affected parts.

??? question "6. Transfer: a new service checks payments. What do you write first?"

    Its component requirements with IDs, each linked to the product requirement it fulfills.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Formats in detail: [Spec-driven development](../../spec-driven-development/index.md), [API contracts](../../api-contracts/index.md), [Architecture documentation](../../architecture-documentation/index.md), [Decision records](../../decision-records/index.md)
- Then choose a structure in [Decide](../03-decide/index.md).

## Sources

Checked 2026-12-27. IDs, times and limits in the example are fictional.

- [AGENTS.md format](https://agents.md/)
- [ADR organization: definitions](https://adr.github.io/)
