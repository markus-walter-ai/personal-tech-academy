# AI Agent Frameworks: Understand

## What it is

An AI agent is a program that lets a language model decide its next step. The model reads a task. It can ask the program to run a function, for example to look up an order. The program runs it and gives the result back. This repeats until the task is done. Agent frameworks are libraries that provide this repeated work, so you do not build it again for each agent.

!!! tip "Key idea"

    The model only decides. Your program runs every action, and the framework organizes the loop between them.

## Overview

Every agent follows the same loop. The frameworks differ in how much of the loop they build for you.

```mermaid
flowchart TD
    T[Task] --> M{Model decides}
    M -->|call a tool| P[Program runs the tool]
    P -->|result| M
    M -->|done| A[Answer]
    class T caller
    class M authority
    class P service
    class A ok
    classDef caller fill:#fff3df,stroke:#a65a0a,color:#172b46
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*What does every agent do?* The model chooses a tool or an answer. The program runs the tool and returns the result to the model.

**Your path through this lesson** (30 minutes, no installation needed)

1. What is an agent? (6 min)
2. What does a framework do for you? (6 min)
3. Which two families of frameworks exist? (6 min)
4. Which framework is which? (6 min)
5. How do you keep an agent under control? (6 min)

You need basic Python. You do not run any code in this lesson.

**Example used in this lesson:** a fictional online shop. A *support agent* answers customer questions. It can call the *Order Service* to read the status of an order.

## Step 1: What is an agent?

!!! tip "Key idea"

    An agent is a loop. The model asks for a tool, the program runs it, and the model reads the result.

A customer asks: "Where is my order 42?" A language model alone cannot know this. The status lives in the Order Service. So the program offers the model a function that it may request.

!!! note "Definition: Tool"

    A tool is a function that the model may ask the program to run. It has a name, a description and typed inputs. **Example:** `get_order_status(order_id)`.

!!! note "Definition: Agent"

    An agent is a program in which a model chooses which tools to call and when to stop. A fixed program with one model call is not an agent.

```mermaid
sequenceDiagram
    participant U as Customer
    participant A as Support agent
    participant M as Model
    participant O as Order Service
    U->>A: Where is order 42?
    A->>M: question + tool list
    M-->>A: call get_order_status("42")
    A->>O: GET /orders/42
    O-->>A: status: shipped
    A->>M: tool result: shipped
    M-->>A: "Order 42 was shipped."
    A-->>U: Order 42 was shipped.
```

*Who does what?* The model only names the tool and its input. The agent program calls the Order Service.

??? question "Quick check: Does the model itself send the request to the Order Service?"

    No. The model only returns a tool call as data. The agent program decides to run it and sends the request.

## Step 2: What does a framework do for you?

!!! tip "Key idea"

    A framework provides the loop, the tool descriptions and the saved state. You write only the tools and the instructions.

You can write the loop yourself with a model API. But each agent then needs the same extra code. A framework provides it once.

!!! note "Definition: Agent loop"

    The agent loop sends the conversation to the model and runs the requested tools. It repeats until the model gives a final answer.

!!! note "Definition: State"

    State is the data an agent keeps between steps. **Example:** the messages so far, a to-do list, or files the agent wrote.

| Task | Without a framework | With a framework |
|---|---|---|
| Describe the tool to the model | write a JSON schema by hand | built from the function signature |
| Repeat until done | write and test the loop | built in |
| Keep the conversation | store and resend messages | saved state, often resumable |
| Stop risky actions | write your own checks | approval and permission settings |

*What do you save?* The repeated plumbing. You still decide what the tools do and what the agent may do.

??? question "Quick check: Name two things you must still write yourself with any framework."

    The tools (what they do and which systems they call) and the instructions or limits for the agent.

## Step 3: Which two families of frameworks exist?

!!! tip "Key idea"

    Some frameworks give you building blocks for your own loop. Others give you a complete agent that you only configure.

The five frameworks fall into two families. The first gives you building blocks. You design the steps and the state yourself. The second gives you a ready agent with its own tools, such as reading files or running commands.

!!! note "Definition: Graph"

    In LangGraph, a graph describes an agent as steps (nodes) and transitions (edges). Each step reads and changes a shared state.

!!! note "Definition: Agent harness"

    An agent harness is a complete, ready agent loop with built-in tools, context handling and safety settings. **Example:** the loop inside Claude Code.

```mermaid
flowchart TD
    F[Agent frameworks] --> B[Building blocks:<br/>you design the flow]
    F --> R[Ready harness:<br/>you configure it]
    B --> LG[LangGraph, LangChain]
    R --> RH[Deep Agents, Claude Agent SDK,<br/>Copilot SDK]
    class F service
    class B,R authority
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
```

*Where does each framework fit?* LangGraph and LangChain are building blocks. Deep Agents and the two SDKs are ready harnesses.

LangChain sits close to the border. It gives you a ready loop but no built-in tools.

??? question "Quick check: Your agent must always follow the same four steps in the same order. Which family fits better?"

    Building blocks, for example a LangGraph graph. You fix the order yourself and use the model only where a decision is needed.

## Step 4: Which framework is which?

!!! tip "Key idea"

    LangChain, LangGraph and Deep Agents form one model-neutral stack. The two SDKs package a vendor's own coding agent.

The LangChain stack has three layers. LangGraph is the runtime at the bottom. LangChain's `create_agent` builds a standard agent on it. Deep Agents adds planning, files and helpers on top. The Claude Agent SDK runs the Claude Code agent from Python or TypeScript. The GitHub Copilot SDK does the same with the Copilot agent runtime.

!!! note "Definition: MCP (Model Context Protocol)"

    MCP is an open protocol for connecting tools and data sources to an agent. A tool written once as an MCP server works with every framework that supports MCP.

!!! note "Definition: Subagent"

    A subagent is a second agent that the main agent starts for one subtask. It has its own context and returns only a short result.

| Framework | Built-in tools | Subagents | Models |
|---|---|---|---|
| LangGraph | none | you build them | any |
| LangChain | none | you build them | many providers |
| Deep Agents | planning, files | yes | many providers |
| Claude Agent SDK | files, shell, web | yes | Claude |
| Copilot SDK | Copilot CLI tools | custom agents | Copilot models or own key |

*What comes ready-made?* The further down the table, the more is built in and the less model choice you have.

The support agent in LangChain needs a tool and one call:

```python title="Python: support agent with LangChain create_agent (not executed)"
from langchain.agents import create_agent
from langchain.tools import tool

@tool
def get_order_status(order_id: str) -> str:
    """Return the shipping status of an order."""
    return "shipped"  # a real tool calls the Order Service

agent = create_agent(model="anthropic:claude-opus-5-5", tools=[get_order_status])
result = agent.invoke({"messages": [{"role": "user", "content": "Where is order 42?"}]})
```

??? question "Quick check: Which framework is the runtime under LangChain and Deep Agents?"

    LangGraph. Both build their agents on the LangGraph runtime.

## Step 5: How do you keep an agent under control?

!!! tip "Key idea"

    Let the agent read freely, but make a person or a rule approve every action that changes data.

An agent decides at run time which tools it calls. A wrong decision can change real data. So each framework lets you limit and approve tool calls.

!!! note "Definition: Human-in-the-loop"

    Human-in-the-loop means the agent pauses before a chosen action. A person approves, changes or rejects it.

| Tool of the support agent | Risk | Setting |
|---|---|---|
| read order status | low | run automatically |
| change delivery address | medium | ask a person first |
| refund payment | high | do not offer this tool |

*Which control fits which tool?* Give the agent only the tools it needs, and require approval for changes.

In the Claude Agent SDK, the options say which tools run without asking:

```python title="Python: tool permissions in the Claude Agent SDK (not executed)"
from claude_agent_sdk import ClaudeAgentOptions

options = ClaudeAgentOptions(
    allowed_tools=["mcp__orders__get_order_status"],  # runs without asking
    disallowed_tools=["Bash"],  # removed from the agent
    permission_mode="default",  # other tools need approval
)
```

!!! warning "A prompt is not a permission"

    "Never refund" in the instructions is only a request to the model. Enforce limits in code: remove the tool or require approval.

??? question "Quick check: Why is removing the refund tool safer than writing 'do not refund' in the prompt?"

    The model cannot call a tool that does not exist. A sentence in the prompt can be ignored or overridden by a crafted customer message.

## Putting it together

```mermaid
sequenceDiagram
    participant U as Customer
    participant A as Agent (framework)
    participant M as Model
    participant O as Order Service
    U->>A: Change address of order 42
    A->>M: question + allowed tools
    M-->>A: call change_address("42", ...)
    Note over A: risky tool: wait for approval
    A->>O: PATCH /orders/42 (after approval)
    O-->>A: 200 OK
    A-->>U: Address changed.
```

*What does a framework add to the loop?* It describes the tools, runs the loop and stops before risky actions.

**You can now:**

- explain agent, tool and agent loop with the support agent example
- say what a framework saves you and what you must still write
- sort the five frameworks into building blocks and ready harnesses
- explain why limits belong in code, not only in the prompt

## Check your understanding

??? question "1. What is the difference between a model call and an agent?"

    A model call returns one answer. In an agent, the model chooses tools in a loop and decides when the task is done.

??? question "2. Who runs a tool: the model or the program?"

    The program. The model only returns the tool name and the inputs as data.

??? question "3. Which of the five frameworks are building blocks, and which are ready harnesses?"

    Building blocks: LangGraph and LangChain. Ready harnesses with built-in tools: Deep Agents, the Claude Agent SDK and the GitHub Copilot SDK.

??? question "4. Spot the mistake: 'Our agent runs with every tool allowed, because the prompt says it must only read.'"

    The prompt does not enforce anything. Remove or block the writing tools, or require approval for them.

??? question "5. Why does MCP matter when you compare frameworks?"

    A tool written as an MCP server can be reused in every framework that supports MCP. This reduces the cost of a later switch.

??? question "6. A team wants an agent that works with models from several providers. Which frameworks fit first?"

    The LangChain stack: LangChain, LangGraph or Deep Agents. The Claude Agent SDK works with Claude models. The Copilot SDK works with Copilot models or a key you bring yourself.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: compare the five frameworks in detail and choose one in [Decide](../03-decide/index.md).
- The [reference system](../../../../reference-system/index.md) describes the fictional online shop.

## Sources

Checked 2026-12-12. Official documentation; the examples are not executed.

- [LangChain: Agents (`create_agent`)](https://docs.langchain.com/oss/python/langchain/agents)
- [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)
- [Deep Agents overview](https://docs.langchain.com/oss/python/deepagents/overview)
- [Claude Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) and [Python reference](https://code.claude.com/docs/en/agent-sdk/python)
- [GitHub Copilot SDK repository](https://github.com/github/copilot-sdk)
- [Model Context Protocol](https://modelcontextprotocol.io/)
