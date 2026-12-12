# AI Agent Frameworks: Decide

## What you will decide

You must build an agent and choose a framework for it. The candidates are LangGraph, LangChain, Deep Agents, the Claude Agent SDK and the GitHub Copilot SDK. None is best everywhere. This level asks five questions in a fixed order. It shows the same support agent in each framework and lists the pros and cons. At the end you write a short architecture decision record (ADR).

!!! tip "Key idea"

    Choose the least framework that covers your control needs, your model choice and your operating limits.

## Overview

Answer the questions from the hardest constraint to the softest. Each question removes some candidates.

```mermaid
flowchart TD
    Q1[1. Agent needed<br/>at all?] --> Q2[2. How much control<br/>over the flow?]
    Q2 --> Q3[3. Built-in tools and<br/>long tasks?]
    Q3 --> Q4[4. Which models<br/>and vendors?]
    Q4 --> Q5[5. Where does<br/>it run?]
    Q5 --> ADR[ADR]
    class ADR ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*In which order do you decide?* First whether you need an agent, then control, features, vendors and operations.

**Your path through this lesson** (45 minutes, no installation needed)

1. Do you need an agent at all? (6 min)
2. How much control over the flow do you need? (9 min)
3. Do you need built-in tools and long tasks? (9 min)
4. Which models and vendors are acceptable? (9 min)
5. Where does the agent run, and how do you contain it? (9 min)

**Before this level** read [Level 1](../01-understand/index.md). The frameworks have no Level 2 pages yet. The code here is short and not executed.

**Example used in this lesson:** the support agent of the fictional online shop. It reads order status from the *Order Service* and may change a delivery address after approval.

## Step 1: Do you need an agent at all?

!!! tip "Key idea"

    If you can write the steps down in advance, write a workflow. Use an agent only when the next step depends on what the model finds.

An agent costs more model calls and is harder to test than fixed code. Many tasks do not need one.

!!! note "Definition: Workflow"

    A workflow is a program with fixed steps. A model may do one step, for example classify a message, but code decides what happens next.

| Task in the shop | Steps known in advance? | Choice |
|---|---|---|
| Sort incoming emails into five queues | yes | one model call in normal code |
| Check order, then send status mail | yes | workflow |
| Answer free customer questions with order data | no | agent |
| Fix a failing test in a repository | no | agent with file tools |

*When is an agent worth it?* When the path to the result is open and the model must explore.

??? question "Quick check: A nightly job summarizes yesterday's orders in one report. Agent or workflow?"

    Workflow. The steps are fixed: read orders, call the model once, store the report.

## Step 2: How much control over the flow do you need?

!!! tip "Key idea"

    When every step and every pause must be exact, draw the flow yourself in LangGraph. A free loop is enough otherwise.

LangGraph does not prescribe prompts or an agent design. You define steps and transitions. Its runtime saves the state after each step.

!!! note "Definition: Checkpoint"

    A checkpoint is a saved copy of the agent state after a step. The run can continue from it after a crash or a pause.

!!! note "Definition: Durable execution"

    Durable execution means a long run survives failures and pauses. It continues from the last checkpoint instead of starting again.

```python title="Python: fixed support flow in LangGraph (not executed)"
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver

def look_up(state: MessagesState):  # step 1: always read the order
    return {"messages": [{"role": "user", "content": "Order 42 status: shipped"}]}
def answer(state: MessagesState):  # step 2: a real step calls the model here
    return {"messages": [{"role": "ai", "content": "Order 42 was shipped."}]}

graph = StateGraph(MessagesState)
graph.add_node(look_up)
graph.add_node(answer)
graph.add_edge(START, "look_up")
graph.add_edge("look_up", "answer")
graph.add_edge("answer", END)
app = graph.compile(checkpointer=InMemorySaver())
```

*What does the graph fix?* The order is always: look up, then answer. A production system uses a database checkpointer instead of memory.

| Need | Free loop (`create_agent`) | Graph (LangGraph) |
|---|---|---|
| Model chooses the next step | yes | only where you add a decision |
| Fixed order of steps | no | yes |
| Pause and resume a run | with middleware and a checkpointer | built into the runtime |

*When do you need the graph?* When the order of steps is a rule and not a model decision.

LangChain's `create_agent` is the opposite end: the model chooses the steps in a standard loop. You extend it with middleware, for example `HumanInTheLoopMiddleware` for approvals.

??? question "Quick check: A refund must always pass a fraud check before a person approves it. LangGraph or a free loop?"

    LangGraph. The order "fraud check, then approval" must never change. A graph fixes it, and checkpoints keep the paused run.

## Step 3: Do you need built-in tools and long tasks?

!!! tip "Key idea"

    For long, open tasks, choose a ready harness. Deep Agents works with any model. The two SDKs bring a vendor's coding agent.

Short tasks with your own tools fit LangChain. Long tasks fill the model's working memory and need planning, files and helpers.

!!! note "Definition: Context window"

    The context window is the amount of text the model can read in one call. Long runs exceed it unless the harness summarizes or moves data to files.

| Need | Deep Agents | Claude Agent SDK | Copilot SDK |
|---|---|---|---|
| Plan with a to-do list | opt-in tool | built in | built in |
| Read and write files | file tools with backends | built in | built in |
| Run shell commands | only with a sandbox backend | built in | built in |
| Subagents | `task` tool | `agents` option | custom agents |

*What do the harnesses bring?* All three handle long tasks. Deep Agents keeps model choice. The SDKs bring the full tool set of a coding agent.

```python title="Python: support agent with Deep Agents (not executed)"
from deepagents import create_deep_agent

agent = create_deep_agent(
    model="anthropic:claude-opus-5-5",
    tools=[get_order_status, change_address],
    system_prompt="You answer questions about orders.",
    interrupt_on={"change_address": True},  # pause for approval
)
```

The tools are the same functions as in the LangChain example. Deep Agents runs on LangGraph, so checkpoints and approvals work the same way.

??? question "Quick check: Why can a ready harness be too much for the support agent?"

    It brings tools the support agent never needs, such as shell and file access. Each extra tool is extra risk and extra context for the model.

## Step 4: Which models and vendors are acceptable?

!!! tip "Key idea"

    The LangChain stack lets you change the model provider. Each SDK ties you to its vendor's models, login and billing.

Ask early who pays and which provider your company allows. This often decides before any technical detail.

!!! note "Definition: BYOK (bring your own key)"

    BYOK means you use your own API key from a model provider instead of the vendor's subscription.

| Framework | Models | Access and billing |
|---|---|---|
| LangGraph, LangChain, Deep Agents | many providers | your provider's API key |
| Claude Agent SDK | Claude | Claude API key; Anthropic Commercial Terms |
| Copilot SDK | Copilot models, or BYOK | GitHub Copilot subscription, or BYOK |

*How strong is the vendor tie?* LangChain lets you switch providers by changing the model string. The SDKs need a migration.

The Copilot SDK runs the same agent runtime as the Copilot CLI. It has packages for TypeScript, Python, Go, .NET, Rust and Java:

```python title="Python: support agent with the Copilot SDK, inside an async function (not executed)"
from pydantic import BaseModel, Field
from copilot import CopilotClient
from copilot.session import PermissionHandler
from copilot.tools import define_tool

class OrderParams(BaseModel):
    order_id: str = Field(description="The order number")
@define_tool(description="Return the shipping status of an order")
async def get_order_status(params: OrderParams) -> dict:
    return {"order_id": params.order_id, "status": "shipped"}

client = CopilotClient(mode="coding-agent")
await client.start()
session = await client.create_session(model="auto", tools={"definitions": [get_order_status]},
    permissions={"on_request": PermissionHandler.approve_all})  # demo only
```

!!! warning "Defaults allow a lot"

    By default the Copilot SDK offers the CLI's own tools, similar to "allow all". `approve_all` approves every call. In production, turn off unneeded tools and decide each request in your own handler.

??? question "Quick check: Your company allows only models from one cloud provider under its own contract. Which frameworks remain?"

    The LangChain stack, if it supports that provider. The Copilot SDK only if BYOK supports that provider; check its documentation. The Claude Agent SDK only if that provider offers Claude and the SDK supports it; check this too.

## Step 5: Where does the agent run, and how do you contain it?

!!! tip "Key idea"

    An agent with shell or file tools can damage the machine it runs on. Run it in an isolated place and allow only the tools it needs.

The frameworks run in different ways. This matters for crashes, security and deployment.

!!! note "Definition: Sandbox"

    A sandbox is an isolated environment, such as a container. The agent's commands inside it cannot reach the rest of the system.

| Framework | How it runs | What to contain |
|---|---|---|
| LangChain, LangGraph | inside your process | your own tools |
| Deep Agents | inside your process | shell only through a sandbox backend |
| Claude Agent SDK | starts the Claude Code program | built-in shell and file tools |
| Copilot SDK | runtime loaded into your process by default | no crash isolation; a child process is an option |

*What must you isolate?* Every harness with shell or file tools. Run it in a container with limited network and file access.

The Claude Agent SDK connects your own tools as an in-process MCP server:

```python title="Python: support agent with the Claude Agent SDK, inside an async function (not executed)"
from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

@tool("get_order_status", "Return the shipping status of an order", {"order_id": str})
async def get_order_status(args):
    return {"content": [{"type": "text", "text": f"Order {args['order_id']}: shipped"}]}

orders = create_sdk_mcp_server(name="orders", tools=[get_order_status])
options = ClaudeAgentOptions(mcp_servers={"orders": orders},
    allowed_tools=["mcp__orders__get_order_status"], disallowed_tools=["Bash", "Write", "Edit"])
async for message in query(prompt="Where is order 42?", options=options):
    print(message)
```

The SDK also offers hooks. A hook runs your code at a fixed point of the loop. It can log or block a tool call.

??? question "Quick check: Why is a container useful even if you trust the model?"

    A crafted customer message or file can trick the model into a harmful command. The container limits the damage.

## Putting it together

The five questions form a decision guide:

```mermaid
flowchart TD
    A{Steps fixed?} -->|yes| W[Workflow or LangGraph]
    A -->|no| B{Long task with<br/>files or shell?}
    B -->|no| L[LangChain create_agent]
    B -->|yes| C{One vendor<br/>acceptable?}
    C -->|no| D[Deep Agents]
    C -->|yes| S[Claude Agent SDK<br/>or Copilot SDK]
    class W,L,D,S ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Which framework fits?* Follow the questions. Then check Step 5 for how the result runs.

**Pros and cons**

| Framework | Pros | Cons |
|---|---|---|
| LangGraph | full control of steps; checkpoints, approvals, streaming; any model | more code; no built-in tools |
| LangChain | short code; many providers; middleware for approvals | the loop is less controlled than a graph; no built-in tools |
| Deep Agents | planning, files, subagents and summaries for any model | more parts and prompts; young project, defaults change between versions |
| Claude Agent SDK | the Claude Code harness: tools, hooks, subagents, MCP, sessions | Claude models only; Python and TypeScript only; strong tools need a sandbox |
| Copilot SDK | Copilot runtime in six languages; BYOK possible | subscription or BYOK; broad default tools; no crash isolation by default; package rename in progress |

*What is the trade-off?* More built-in features mean less code, but also less model choice and more to contain.

Teams also **combine** them. One example is a LangGraph workflow that calls a Claude Agent SDK agent for one open coding step. The same MCP server can then serve tools to both.

**Example ADR: support agent for the online shop**

| Part | Content |
|---|---|
| Context | Customers ask free questions about orders. The agent reads order status and may change addresses. Company policy allows two model providers. |
| Options | LangGraph, LangChain `create_agent`, Deep Agents, Claude Agent SDK, Copilot SDK |
| Decision | LangChain `create_agent` with two tools and `HumanInTheLoopMiddleware` for address changes. Tools are written once as an MCP server. |
| Consequences | Provider can change by model string. No shell or file tools to contain. If refunds with fixed checks arrive, that flow moves to LangGraph. |

**You can now:**

- decide whether a task needs an agent or a workflow
- place the five frameworks by control, built-in tools, vendor tie and runtime
- name the main pros and cons of each framework
- write a short ADR for an agent framework choice

## Check your understanding

??? question "1. A team wants a coding agent that edits files in a repository and runs tests. It already uses Claude. What do you suggest?"

    The Claude Agent SDK. It brings file, shell and test tools ready-made. Run it in a container and allow only the tools it needs.

??? question "2. A bank needs an agent that must stop for approval before every payment and continue after a restart. What fits best?"

    LangGraph. A graph fixes the approval step, and checkpoints with a durable store let the run continue after a restart.

??? question "3. Spot the mistake: 'We chose Deep Agents for a bot that only looks up one order status.'"

    The task is short and has one tool. LangChain `create_agent` or even a workflow is enough. Deep Agents adds planning, files and subagents that the bot does not need.

??? question "4. A company writes its backend in .NET and Go. Its developers all have GitHub Copilot. Which framework is a natural candidate?"

    The GitHub Copilot SDK. It has .NET and Go packages and uses the existing Copilot access. Limit the default tools and the permission handler.

??? question "5. Why is the Copilot SDK's default in-process runtime a risk for a server?"

    The runtime runs inside your process without crash isolation or sandbox. A crash or a harmful command affects the whole server. Run it as a child process or in a container.

??? question "6. How do you keep a later framework switch cheap?"

    Write tools as MCP servers or as plain functions without framework code. Keep business rules and approvals in your own code.

??? question "7. Your agent must use models from three providers and run long research tasks with notes in files. What do you choose?"

    Deep Agents. It keeps model choice and brings planning, file tools, subagents and summaries for long runs.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Review the basics in [Level 1](../01-understand/index.md).
- Not yet available: Level 2 to 5 for each framework, with traced and executed examples.

## Sources

Checked 2026-12-12. Official documentation; the code is not executed and the ADR is a fictional example.

- [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangChain: Agents (`create_agent`, middleware, human-in-the-loop)](https://docs.langchain.com/oss/python/langchain/agents)
- [Deep Agents overview](https://docs.langchain.com/oss/python/deepagents/overview)
- [Claude Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) and [Python reference](https://code.claude.com/docs/en/agent-sdk/python)
- [GitHub Copilot SDK repository](https://github.com/github/copilot-sdk) and [Getting started](https://github.com/microsoft/copilot-sdk/blob/main/docs/getting-started.md)
- [Model Context Protocol](https://modelcontextprotocol.io/)
