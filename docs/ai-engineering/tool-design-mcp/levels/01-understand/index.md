# Tool Design and MCP: Understand

## What it is

A tool is a function that an agent's model may ask the program to run. The model cannot read the tool's code. It only reads the tool's name, its description and the schema of its inputs. So the quality of these few lines decides whether the model picks the right tool with the right values. The Model Context Protocol (MCP) is a standard way to offer such tools to many different agent programs.

!!! tip "Key idea"

    Design a tool for a reader who sees only its name, description and inputs, and who cannot ask a question.

## Overview

Good tools come from four decisions. MCP then makes them reusable.

```mermaid
flowchart TD
    C[Choose few,<br/>task-shaped tools] --> D[Describe when<br/>to use them]
    D --> R[Return short,<br/>useful results]
    R --> E[Write errors that<br/>say what to do]
    E --> M[Offer them<br/>through MCP]
    class M ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*How do you get good tools?* Choose, describe, shape results and errors, then share them through MCP.

**Your path through this lesson** (30 minutes, no installation needed)

1. Why does tool design decide the agent's quality? (6 min)
2. How many tools, and how big? (6 min)
3. What should a tool return? (6 min)
4. What is MCP? (6 min)
5. What can an MCP server offer? (6 min)

You need [The Agent Loop, Level 1](../../../agent-loop/levels/01-understand/index.md).

**Example used in this lesson:** the support agent of the fictional online shop. It reads orders from the *Order Service* and may change a delivery address.

## Step 1: Why does tool design decide the agent's quality?

!!! tip "Key idea"

    The model chooses tools only from their text. A vague description leads to wrong calls, even with a strong model.

!!! note "Definition: Tool description"

    A tool description is the text that tells the model what a tool does and when to use it. It is part of the tool definition.

| Weak definition | Better definition |
|---|---|
| name `query`, description "Gets data" | name `get_order_status`, description "Return the shipping status of one order. Use it when a customer asks where an order is." |
| input `id` (any text) | input `order_id`, 1 to 3 digits, for example `42` |

*What makes the second version better?* The name and description say what it does and when. The input name says which ID is meant.

A good test: give the definition to a new colleague without the code. If they would ask a question, the model would guess.

??? question "Quick check: Why is an input called user_id better than an input called user?"

    `user` could be a name, an email or an ID. `user_id` says exactly which value the tool expects.

## Step 2: How many tools, and how big?

!!! tip "Key idea"

    Offer a few tools that match the user's tasks. More tools do not make an agent better.

Each tool definition is sent with every request. Many similar tools fill the context and make the choice harder.

!!! note "Definition: Task-shaped tool"

    A task-shaped tool does one complete step of a user task. It hides the many small API calls behind it. **Example:** `search_logs` instead of `read_logs` plus a filter in the prompt.

| Tool set for the support agent | Problem |
|---|---|
| `get_order`, `get_shipment`, `get_carrier`, `get_tracking` | four calls for one question; the model must combine them |
| `get_order_status` (returns what the customer needs) | one call answers "where is my order?" |
| `run_sql(query)` | far too powerful; any data, any change |

*Which tool set fits?* The task-shaped tool. The fine-grained set wastes turns, and the generic one is unsafe.

??? question "Quick check: Your agent has 40 tools and often picks the wrong one. Name one fix."

    Merge similar tools into task-shaped ones and remove unneeded tools. Related tools can also get a clear name prefix.

## Step 3: What should a tool return?

!!! tip "Key idea"

    Return what the model needs for the next step, in few tokens. Return errors that say what to do next.

A tool result stays in the conversation history. It is sent again with every later request. So a large result costs money on every turn.

| Result of `get_order_status("42")` | Effect |
|---|---|
| the full order record with 80 fields | many tokens, the status is hard to find |
| `{"order_id": "42", "status": "shipped"}` | short and clear |
| error: "Error executing tool" | the model cannot react |
| error: "Order 999 not found. Ask the customer to check the number." | the model asks the customer |

*What makes a result useful?* It is short, it uses clear names, and an error points to the next step.

??? question "Quick check: A tool returns internal database IDs like 'a81f-…'. What is the problem?"

    The model cannot use or explain them. Return meaningful values, such as the order number and a readable status.

## Step 4: What is MCP?

!!! tip "Key idea"

    MCP separates the agent program from the tools. A tool server written once works with every MCP host.

Without a standard, each agent framework needs its own tool code. MCP defines one protocol between the agent application and the tool provider.

!!! note "Definition: MCP host"

    The MCP host is the agent application that uses tools. **Example:** Claude Code, an IDE, or your own agent program.

!!! note "Definition: MCP server"

    An MCP server is a program that offers tools and data to hosts through MCP. **Example:** an Order Service server with `get_order_status`.

```mermaid
flowchart TD
    H[Host:<br/>agent program] --> C1[MCP client]
    C1 --> S1[MCP server:<br/>Order Service]
    H --> C2[MCP client]
    C2 --> S2[MCP server:<br/>CRM]
    class H service
    class S1,S2 authority
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
```

*How are host and servers connected?* The host has one MCP client per server. Each client talks to exactly one server.

??? question "Quick check: Your company uses two agent frameworks. Why write the order tools as an MCP server?"

    Both frameworks can use the same server. You write and secure the tools once.

## Step 5: What can an MCP server offer?

!!! tip "Key idea"

    A server offers tools for the model, resources for the application, and prompts for the user.

!!! note "Definition: Resource"

    A resource is data that an MCP server offers for reading, addressed by a URI. **Example:** `order://42` returns a text view of order 42.

| Feature | Who decides to use it | Example in the Order Service server |
|---|---|---|
| tool | the model, during the loop | `get_order_status`, `change_delivery_address` |
| resource | the host application | `order://42` as context for the agent |
| prompt | the user, for example by a command | template "summarize this order for a customer" |

*Who triggers each feature?* Tools are chosen by the model. The application reads resources, and the user picks prompts.

!!! warning "A server is code with your permissions"

    An MCP server runs actions for the agent. Install only servers you trust, and let a person approve sensitive actions.

??? question "Quick check: Should 'refund a payment' be a resource or a tool?"

    A tool, because it changes data. Resources are for reading only.

## Putting it together

```mermaid
sequenceDiagram
    participant M as Model
    participant H as Host
    participant S as Order Service MCP server
    H->>S: which tools do you offer?
    S-->>H: get_order_status (name, description, schema)
    H->>M: question + tool definitions
    M-->>H: call get_order_status("42")
    H->>S: call get_order_status("42")
    S-->>H: {"status": "shipped"}
    H->>M: tool result
```

*How do design and MCP work together?* The server publishes good definitions. The host passes them to the model and forwards its calls.

**You can now:**

- write a clear tool name, description and input
- explain why few task-shaped tools beat many small ones
- shape short tool results and helpful errors
- explain host, client and server in MCP
- tell tools, resources and prompts apart

## Check your understanding

??? question "1. The model only sees three things about a tool. Which?"

    Its name, its description and the schema of its inputs.

??? question "2. Why can a large tool result make every later turn more expensive?"

    The result stays in the history and is sent again with each request.

??? question "3. Spot the mistake: 'We give the agent run_sql(query) so it can answer every question.'"

    The tool is far too powerful. The model can read or change any data. Offer task-shaped tools with only the needed rights.

??? question "4. What is the difference between an MCP host and an MCP server?"

    The host is the agent application that uses tools. The server offers tools and data to hosts.

??? question "5. A tool fails with 'Error executing tool'. How do you improve it?"

    Return a specific message that says what went wrong and what to do next, for example "Order 999 not found. Ask the customer to check the number."

??? question "6. Which MCP feature fits a read-only order view that the application loads as context?"

    A resource, for example `order://42`.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace the MCP messages, errors and transports in [Level 2](../02-trace/index.md).
- Build: write and test the Order Service MCP server in [Level 4](../04-build/index.md).

## Sources

Checked 2026-12-12.

- [Anthropic: Writing effective tools for agents (2025-09-11)](https://www.anthropic.com/engineering/writing-tools-for-agents)
- [Model Context Protocol specification, version 2026-07-28](https://modelcontextprotocol.io/specification/latest): architecture and server features
- [MCP specification: Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
