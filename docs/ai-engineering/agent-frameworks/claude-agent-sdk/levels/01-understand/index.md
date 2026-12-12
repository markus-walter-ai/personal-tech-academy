# Claude Agent SDK: Understand

## What it is

The Claude Agent SDK is a library that runs the Claude Code agent from your own Python or TypeScript program. You do not write the agent loop yourself. The SDK sends the requests, runs the tools, manages the context and stops when the task is done. It comes with built-in tools for files, commands and the web, and you can add your own tools. Your job is to decide what the agent may use and do.

!!! tip "Key idea"

    With the SDK you configure an agent instead of building one. The configuration decides its power and its risks.

## Overview

```mermaid
flowchart TD
    P[Your program:<br/>prompt and options] --> S[Agent SDK:<br/>loop and context]
    S --> T[Tools: built-in<br/>and your own]
    S --> C[Controls: rules,<br/>hooks, callback]
```

*Who runs the loop?* The SDK. Your program supplies the prompt, the tools and the controls.

**Your path through this lesson** (30 minutes, no installation needed)

1. What does the SDK do for you? (6 min)
2. Which tools can the agent use? (6 min)
3. How do you add your own tools? (6 min)
4. How do you control what the agent may do? (6 min)
5. When does the SDK fit? (6 min)

You need [AI Agent Frameworks, Level 1](../../../levels/01-understand/index.md).

**Example used in this lesson:** the shop's support agent built with the SDK. It reads orders and can change delivery addresses through the *Order Service*.

## Step 1: What does the SDK do for you?

!!! tip "Key idea"

    The SDK contains the same agent loop and context management that power Claude Code.

!!! note "Definition: Agent harness"

    An agent harness is the code around the model that runs the loop, executes tools, manages context and enforces limits.

| Task | Manual loop on the Messages API | Agent SDK |
|---|---|---|
| send requests and loop on tool calls | your code | the SDK |
| run file, shell and web tools | you write them | built in |
| manage long contexts | your code | the SDK |
| permissions and hooks | your code | configurable |

*What do you still write?* The prompt, your own tools, the permission rules and the code that handles the results.

??? question "Quick check: What is the difference between the Agent SDK and the Claude API's tool runner?"

    The tool runner only loops over tools that you define. The Agent SDK is the full Claude Code harness with built-in tools, hooks and permissions.

## Step 2: Which tools can the agent use?

!!! tip "Key idea"

    By default the agent gets powerful built-in tools. Turn off what the task does not need.

| Tool group | Examples | Support agent needs it? |
|---|---|---|
| files | Read, Write, Edit | no |
| commands | Bash | no |
| web | WebSearch, WebFetch | no |
| your own tools | `get_order_status`, `change_delivery_address` | yes |

*Why turn off the built-in tools for the support agent?* It must only work with orders. A shell or web tool would add risk without any benefit; see [Agent Security](../../../../agent-security/index.md).

The option `tools=[]` removes all built-in tools. Your own tools stay available.

??? question "Quick check: A coding agent should read and edit files but not run commands. What do you configure?"

    Allow the file tools and remove Bash, for example with `disallowed_tools=["Bash"]`.

## Step 3: How do you add your own tools?

!!! tip "Key idea"

    You write a Python function, mark it with `@tool`, and put it on an in-process MCP server.

!!! note "Definition: In-process MCP server"

    An in-process MCP server is an MCP server that runs inside your program. The SDK connects it to the agent without a separate process.

| Step | Code element |
|---|---|
| define the tool | `@tool("get_order_status", "description", {"order_id": str})` |
| collect tools | `create_sdk_mcp_server(name="orders", tools=[...])` |
| pass to the agent | `mcp_servers={"orders": server}` |
| name that Claude sees | `mcp__orders__get_order_status` |

*Why MCP?* The SDK uses the same standard as other hosts; see [Tool Design and MCP](../../../../tool-design-mcp/index.md).

??? question "Quick check: What name must you use in allowed_tools for the tool get_order_status on the server orders?"

    `mcp__orders__get_order_status`.

## Step 4: How do you control what the agent may do?

!!! tip "Key idea"

    Several layers decide each tool call. They are rules, a permission mode, hooks in your code and a callback that can ask a person.

!!! note "Definition: Hook"

    A hook is a function that the SDK calls at a fixed event, for example before a tool runs. It can allow, deny or change the call.

| Control | Example for the support agent |
|---|---|
| allow and deny rules | reads run without asking; Bash is denied |
| permission mode | `default`: calls that need approval go to your callback |
| hook `PreToolUse` | deny address changes for shipped orders |
| `can_use_tool` callback | ask a person before an address change |
| limits | `max_turns=8`, `max_budget_usd=0.50` |

*Which control can a prompt injection not change?* All of them. They run in your code, not in the model.

??? question "Quick check: Why check shipped orders in a hook, and not only in the system prompt?"

    The model can ignore or be tricked out of a prompt rule. The hook runs in code before every call.

## Step 5: When does the SDK fit?

!!! tip "Key idea"

    Choose the SDK when you want a capable Claude agent quickly and host it yourself. It suits file, shell and custom tools.

| Need | SDK fit |
|---|---|
| a coding or file agent on your own servers | good |
| a support agent with custom tools and approvals | good |
| a fixed workflow with durable pauses of days | weaker; consider [LangGraph](../../../langgraph/index.md) |
| any model provider | weak; the SDK runs Claude |

*What do you need to run it?* The SDK package, the Claude Code runtime that it uses, and API credentials. Each run costs tokens.

??? question "Quick check: Why is the SDK a weaker fit for a workflow that must wait days for an approval?"

    The SDK runs an agent session. Durable workflow state with pauses of days is a strength of graph frameworks with checkpointers.

## Putting it together

| Part | Support agent setting |
|---|---|
| harness | the SDK runs the loop and context |
| tools | no built-in tools; two order tools on an in-process MCP server |
| controls | allow reads; hook blocks shipped orders; callback asks a person |
| limits | 8 turns, 0.50 USD per run |

*What will Level 2 show?* The exact order in which these controls decide a tool call.

**You can now:**

- explain what the Agent SDK does compared with a manual loop
- choose which built-in tools an agent needs
- add your own tools through an in-process MCP server
- name the control layers: rules, modes, hooks, callback and limits
- decide when the SDK fits a task

## Check your understanding

??? question "1. What is an agent harness?"

    The code around the model that runs the loop, executes tools, manages context and enforces limits.

??? question "2. How does Claude see a custom tool named change_delivery_address on the server orders?"

    As `mcp__orders__change_delivery_address`.

??? question "3. Spot the mistake: 'Our support agent keeps all built-in tools, in case they are useful.'"

    Unneeded tools such as Bash add risk. Remove them with `tools=[]` or deny rules.

??? question "4. What can a PreToolUse hook do?"

    Inspect a tool call before it runs and allow, deny or change it.

??? question "5. Which two options limit the cost of one run?"

    `max_turns` and `max_budget_usd`.

??? question "6. What does an in-process MCP server save compared with a normal MCP server?"

    A separate process. It runs inside your program.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace how a tool call is decided in [Level 2](../02-trace/index.md).

## Sources

Checked 2026-12-13 against claude-agent-sdk 0.2.193 for Python.

- [Claude Agent SDK: Overview](https://code.claude.com/docs/en/agent-sdk/overview)
- [Claude Agent SDK: Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)
- [Claude Agent SDK: Permissions](https://code.claude.com/docs/en/agent-sdk/permissions)
