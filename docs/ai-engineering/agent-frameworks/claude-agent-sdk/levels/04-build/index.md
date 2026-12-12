# Claude Agent SDK: Build

## What you will build

You build the shop's support agent with the Claude Agent SDK for Python. It has two custom tools on an in-process MCP server and no built-in tools. Reads run without asking, and a hook blocks changes to shipped orders. A callback asks a person before any address change, and limits cap turns and cost. Offline tests check every piece without a model. An optional live run uses a real Claude session.

!!! tip "Key idea"

    Keep tools, hooks and the permission callback as plain functions. Then you can test the agent's rules without paying for a model.

## Overview

```mermaid
flowchart TD
    S1[1. Custom tools] --> S2[2. In-process<br/>MCP server]
    S2 --> S3[3. Hook and<br/>callback]
    S3 --> S4[4. Options:<br/>tools and limits]
    S4 --> S5[5. Test offline,<br/>run live]
```

*How do the stages build on each other?* All parts live in `agent.py`; `test_agent.py` tests them without a model.

**Your path through this lesson** (45 minutes)

1. How do I write a custom tool? (9 min)
2. How do I connect the tools to the agent? (8 min)
3. How do I add a hook and an approval callback? (10 min)
4. How do I limit tools, turns and cost? (8 min)
5. How do I test offline and run live? (10 min)

You need [Level 2](../02-trace/index.md), Python 3.10 or later and basic Python. **Lab used in this lesson:** `lab/` in this folder.

Set up once, from a local copy of this repository:

```sh title="Terminal: set up and test the lab"
cd docs/ai-engineering/agent-frameworks/claude-agent-sdk/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

On 2026-12-13 with claude-agent-sdk 0.2.193 and Python 3.12 the result was `6 passed`.

## Step 1: How do I write a custom tool?

!!! tip "Key idea"

    A tool is an async function that takes a dictionary of arguments and returns content blocks.

```python title="agent.py (excerpt): a custom tool"
@tool("get_order_status", "Return the status of one order. Use it when a customer asks about an order.",
      {"order_id": str})
async def get_order_status(args: dict[str, Any]) -> dict[str, Any]:
    order = ORDERS.get(args["order_id"])
    if order is None:
        return text(f"Order {args['order_id']} not found. Ask the customer to check the number.", True)
    return text(f"Order {args['order_id']}: {order['status']}, delivery to {order['address']}.")
```

| Part | Purpose |
|---|---|
| name and description | what Claude sees to choose the tool |
| `{"order_id": str}` | the input schema |
| `text(..., True)` | a result with `is_error` for an expected failure |

*How does the change tool stay safe on retries?* It stores each `request_id` and changes the address only once (`test_change_is_idempotent`).

??? question "Quick check: How do the tests call a tool without the SDK's loop?"

    Through its handler: `asyncio.run(agent.get_order_status.handler({"order_id": "999"}))`.

## Step 2: How do I connect the tools to the agent?

!!! tip "Key idea"

    Put the tools on an in-process MCP server and pass the server in the options.

```python title="agent.py (excerpt): in-process MCP server"
SERVER = create_sdk_mcp_server(name="orders", version="1.0.0",
                               tools=[get_order_status, change_delivery_address])
CHANGE_TOOL = "mcp__orders__change_delivery_address"
```

| Value in the test | Meaning |
|---|---|
| `SERVER["type"] == "sdk"` | the server runs inside the program |
| `SERVER["name"] == "orders"` | the middle part of every tool name |
| `CHANGE_TOOL` | the full name for hooks and rules |

*Why keep the full tool name in a constant?* Hooks, rules and the callback all compare against it. One typo would silently skip a check.

??? question "Quick check: The server is renamed to 'shop'. What must change?"

    Every full tool name, such as `mcp__shop__change_delivery_address`, in rules, matchers and the callback.

## Step 3: How do I add a hook and an approval callback?

!!! tip "Key idea"

    The hook enforces a business rule before any approval. The callback asks a person and denies by default.

| Function | Test | Checks |
|---|---|---|
| `block_shipped_orders` | `test_hook_denies_changes_to_shipped_orders` | deny for order 42; `{}` for order 43 |
| `can_use_tool` | `test_permission_callback_asks_a_person` | allow on yes, deny on no, deny for Bash |

*How does the test replace the person?* `APPROVER["ask"]` is swapped for a function that returns yes or no.

!!! warning "Show the real arguments"

    The lab's `ask_person` prints the full tool input. A real interface must also show the new address and the order, not only the tool name.

??? question "Quick check: Why is the shipped-order rule in a hook and not in the callback?"

    Hooks run first, in every permission mode. The rule then holds even if someone changes the mode or adds an allow rule.

## Step 4: How do I limit tools, turns and cost?

!!! tip "Key idea"

    Remove the built-in tools, allow only reads, and cap turns and budget.

```python title="agent.py (excerpt): options"
return ClaudeAgentOptions(
    system_prompt="You are the support agent of an online shop. Answer only about orders.",
    mcp_servers={"orders": SERVER},
    tools=[],                                            # no built-in tools at all
    allowed_tools=["mcp__orders__get_order_status"],     # reads run without asking
    hooks={"PreToolUse": [HookMatcher(matcher=CHANGE_TOOL, hooks=[block_shipped_orders])]},
    can_use_tool=can_use_tool,
    max_turns=8,
    max_budget_usd=0.50,
)
```

| Option | Effect |
|---|---|
| `tools=[]` | no Read, Write, Bash or web tools; custom MCP tools stay |
| `allowed_tools` | reads skip the callback |
| `max_turns`, `max_budget_usd` | the run stops at 8 turns or 0.50 USD |

*Where does the change tool get approved?* Nowhere in the options. It falls through to the hook and then to the callback.

??? question "Quick check: What does tools=[] do in the command that the SDK starts?"

    It passes an empty tool list to Claude Code, which turns off all built-in tools. The SDK source and the CLI help both state this.

## Step 5: How do I test offline and run live?

!!! tip "Key idea"

    Offline tests check the rules for free. A live run checks the whole agent, but costs tokens.

| Kind | What runs | Cost |
|---|---|---|
| offline tests (`pytest`) | tools, hook, callback, options | free |
| live run (`python agent.py "Where is order 43?"`) | a real Claude session with the SDK | tokens; needs credentials |

*Was the live run tested for this lesson?* No. Only the offline tests ran. A live run needs Claude Code, API credentials and money.

```sh title="Terminal: optional live run (not run for this lesson)"
export ANTHROPIC_API_KEY=...        # or another supported sign-in
python agent.py "Change order 43 to Hill Street 3, request req-7"
```

??? question "Quick check: Which behavior can only a live run show?"

    Whether Claude chooses the right tool, passes good arguments and writes a good reply. That needs evals, as in Agent Evaluation.

## Putting it together

```mermaid
sequenceDiagram
    participant C as Claude
    participant S as Agent SDK
    participant H as Your hook and callback
    participant T as Your tools
    C->>S: change_delivery_address(43)
    S->>H: hook, then callback
    H-->>S: person approved
    S->>T: run tool
    T-->>C: result text
```

*What did you build?* A support agent whose powers are limited by code that you tested.

**You can now:**

- write custom tools with the `@tool` decorator
- connect tools through an in-process MCP server
- enforce rules with a PreToolUse hook and a permission callback
- remove built-in tools and cap turns and cost
- test the agent's rules offline and plan a live run

## Check your understanding

??? question "1. Why are the tool handlers async functions?"

    The SDK runs them inside its async loop. The tests run them with asyncio.run.

??? question "2. What happens if the hook's matcher has a typo?"

    The hook never runs, so the shipped-order rule is silently skipped. A test that calls through the full name catches it.

??? question "3. Spot the mistake: 'We set allowed_tools to both tools, so the person approves each change.'"

    An allow rule approves the change before the callback runs. The person is never asked.

??? question "4. What do offline tests not prove?"

    That Claude uses the tools well. That needs live runs and evals.

??? question "5. Why does the lab deny every unknown tool in the callback?"

    Deny by default stops tools that nobody planned for.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Back to the overview: [AI Agent Frameworks](../../../index.md).

## Sources

Checked 2026-12-13. The offline tests ran with claude-agent-sdk 0.2.193 and Python 3.12: 6 passed. The live run was not executed.

- [Claude Agent SDK: Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)
- [Claude Agent SDK: Hooks](https://code.claude.com/docs/en/agent-sdk/hooks)
- [Claude Agent SDK: Permissions](https://code.claude.com/docs/en/agent-sdk/permissions)
