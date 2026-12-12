# LangGraph: Understand

## What it is

LangGraph is a library for building agents and workflows as graphs. You describe the steps of a task as nodes and connect them with edges. A shared state object carries the data from step to step. LangGraph runs the graph, saves the state after each step, and can pause and resume a run. You decide the flow; the model is used only inside the nodes where you need it.

!!! tip "Key idea"

    A LangGraph graph is a workflow that you can read. Nodes do the work, edges choose the next step, and the state carries the data.

## Overview

```mermaid
flowchart TD
    S[START] --> U[understand:<br/>read the request]
    U --> L[lookup:<br/>get the order]
    L --> D{shipped?}
    D -->|yes| R[refuse]
    D -->|no| A[approve:<br/>ask a person]
```

*How does this graph work?* Each box is a node. The diamond is a conditional edge that chooses the next node from the state.

**Your path through this lesson** (30 minutes, no installation needed)

1. What is the state? (6 min)
2. What are nodes and edges? (6 min)
3. How does a graph choose its path? (6 min)
4. What do checkpoints add? (6 min)
5. When does LangGraph fit? (6 min)

You need [AI Agent Frameworks, Level 1](../../../levels/01-understand/index.md).

**Example used in this lesson:** the shop's address-change workflow. A customer asks to change the delivery address of an order. The graph checks the order, asks a person, and changes it.

## Step 1: What is the state?

!!! tip "Key idea"

    The state is one shared record that every node can read. A node returns only the fields that it changes.

!!! note "Definition: State"

    In LangGraph, the state is a typed record, often a Python `TypedDict`, that holds all data of one run.

| State field | Set by node | Example value |
|---|---|---|
| `request` | the caller | "Change order 43 to Hill Street 3" |
| `order_id`, `new_address` | `understand` | "43", "Hill Street 3" |
| `order_status` | `lookup` | "in packing" |
| `approved` | `approve` | true |

*How does a field get its value?* A node returns a dictionary such as `{"order_status": "in packing"}`. LangGraph merges it into the state.

??? question "Quick check: The lookup node returns only order_status. What happens to order_id?"

    It keeps its value. LangGraph merges the returned fields into the existing state.

## Step 2: What are nodes and edges?

!!! tip "Key idea"

    A node is a normal function. An edge says which node runs next.

!!! note "Definition: Node and edge"

    A node is a function that receives the state and returns updates. An edge connects two nodes and fixes the order in which they run.

| Element | In the address-change graph |
|---|---|
| node that calls a model | `understand` could ask a model to extract the order and address |
| node that calls a tool | `lookup` reads the Order Service |
| node that asks a person | `approve` pauses the run |
| special nodes | `START` and `END` mark the start and end |

*Must every node call a model?* No. Most nodes are plain code. That makes the graph cheap and testable.

??? question "Quick check: Why can you unit-test a LangGraph node without the graph?"

    A node is a normal function. You can call it with a state dictionary and check the returned updates.

## Step 3: How does a graph choose its path?

!!! tip "Key idea"

    A conditional edge is a function that reads the state and returns the name of the next node.

| After node | Condition | Next node |
|---|---|---|
| `lookup` | order is shipped | `refuse` |
| `lookup` | order is not shipped | `approve` |
| `approve` | the person said yes | `change` |
| `approve` | the person said no | `cancelled` |

*Who decides the path?* Your code in the conditional edge. A model can also decide, if a node writes its choice into the state.

This makes LangGraph good for the workflow patterns from [Agent Patterns](../../../../agent-patterns/index.md): routing, chaining and loops are edges.

??? question "Quick check: How would you build an agent loop, where the model calls tools until it is done?"

    Use a model node and a tool node. A conditional edge goes back to the model while it requests tools, and to END when it is done.

## Step 4: What do checkpoints add?

!!! tip "Key idea"

    A checkpointer saves the state after each step. A run can then pause, survive a restart and continue.

!!! note "Definition: Checkpointer and thread"

    A checkpointer stores the state of a run after each step. A thread ID names one run, so the program can load and continue it later.

| Without a checkpointer | With a checkpointer |
|---|---|
| the run must finish in one go | the run can pause, for example for approval |
| a crash loses the progress | the run continues from the last saved step |
| no history of states | you can inspect past states of the thread |

*Which checkpointer for production?* A database-backed one. The in-memory saver is for tests and demos.

??? question "Quick check: Two customers change addresses at the same time. How does LangGraph keep their runs apart?"

    Each run uses its own thread ID, so each has its own saved state.

## Step 5: When does LangGraph fit?

!!! tip "Key idea"

    Choose LangGraph when you need control of the flow, durable state or human approval steps, with any model provider.

| Need | LangGraph fit |
|---|---|
| a workflow with clear steps and approvals | good |
| long runs that must survive restarts | good: checkpoints |
| a ready coding agent with file and shell tools | weak: you build the tools; consider a ready harness |
| one model call | too much; call the model directly |

*What does LangGraph not give you?* Ready tools and prompts. You build the steps yourself, or use a layer on top such as LangChain's agents.

??? question "Quick check: Why is LangGraph a good fit for the address-change workflow?"

    The steps are known, a person must approve, and the run must survive a pause. These are graph, interrupt and checkpoint features.

## Putting it together

| Concept | Address-change graph |
|---|---|
| state | request, order, address, status, approval, reply |
| nodes | understand, lookup, approve, change, refuse, cancelled |
| edges | fixed edges plus two conditional edges |
| checkpoints | the run pauses at approve and resumes later |

*What will you see in Level 2?* How a real run moves through these nodes and pauses.

**You can now:**

- explain the state and how nodes update it
- describe nodes, edges, START and END
- explain how conditional edges choose the path
- explain what checkpointers and thread IDs add
- decide when LangGraph fits a task

## Check your understanding

??? question "1. What does a LangGraph node receive, and what does it return?"

    It receives the state and returns a dictionary with the fields that it changes.

??? question "2. What is a conditional edge?"

    A function that reads the state and returns the name of the next node.

??? question "3. Spot the mistake: 'We use InMemorySaver in production so runs survive restarts.'"

    An in-memory saver loses everything when the process ends. Use a database-backed checkpointer.

??? question "4. What is a thread ID used for?"

    It names one run, so the program can save, load and continue that run's state.

??? question "5. Why are most nodes plain code and not model calls?"

    Plain code is cheap, fast and testable. The model is used only where judgment is needed.

??? question "6. Name one task where LangGraph is too much."

    A single model call, such as classifying one email.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace a run with a pause and resume in [Level 2](../02-trace/index.md).

## Sources

Checked 2026-12-12 against LangGraph 1.3.3.

- [LangGraph: Overview](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangGraph: Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [LangGraph: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
