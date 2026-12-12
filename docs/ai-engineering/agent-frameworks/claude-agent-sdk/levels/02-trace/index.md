# Claude Agent SDK: Trace

## What it is

Level 1 named the controls of the Claude Agent SDK. This level traces how they decide one tool call, in the exact order that the SDK applies them. You follow three calls of the support agent. The first is a read, the second changes a shipped order, and a person must approve the third. You also see what your tool returns to Claude, and how the run ends.

!!! tip "Key idea"

    Every tool call passes the same checks in a fixed order. The first check that decides ends the evaluation.

## Overview

```mermaid
flowchart TD
    H[1. Hooks] --> D[2. Deny rules]
    D --> M[3. Permission mode]
    M --> A[4. Allow rules]
    A --> C[5. can_use_tool<br/>callback]
```

*Which check runs first?* Hooks. The callback runs only when no earlier check has decided. Ask rules from settings files sit between deny rules and the mode; this lesson does not use them.

**Your path through this lesson** (40 minutes, no installation needed)

1. In which order are tool calls decided? (8 min)
2. How is a read call allowed? (8 min)
3. How does a hook deny a call? (8 min)
4. How does the callback ask a person? (8 min)
5. What does a tool return, and how does the run end? (8 min)

You need [Level 1](../01-understand/index.md) and [Agent Security, Level 1](../../../../agent-security/levels/01-understand/index.md).

**Example used in this lesson:** the Level 4 lab configuration. Reads are allowed, a hook guards address changes, and the callback asks a person.

## Step 1: In which order are tool calls decided?

!!! tip "Key idea"

    Hooks and deny rules come first, so they cannot be bypassed by a permissive mode or an allow rule.

| Order | Check | Effect |
|---|---|---|
| 1 | hooks | can deny the call or pass it on |
| 2 | deny rules (`disallowed_tools`) | a match denies; the callback is not called |
| 3 | permission mode | for example `acceptEdits` approves file edits |
| 4 | allow rules (`allowed_tools`) | a match approves the call |

*What comes last?* The `can_use_tool` callback, for calls that no earlier step decided.

!!! warning "Allow rules do not limit bypassPermissions"

    In the mode `bypassPermissions`, unlisted tools run without asking. Only hooks and deny rules still stop calls.

??? question "Quick check: A hook returns allow. Can a deny rule still block the call?"

    Yes. A hook's allow does not skip the deny rules.

## Step 2: How is a read call allowed?

!!! tip "Key idea"

    A matching allow rule approves the call without asking anyone.

| Check | Call `mcp__orders__get_order_status(order_id="43")` |
|---|---|
| hooks | the hook matches only the change tool; not called |
| deny rules | no match |
| permission mode | `default`: no automatic approval |
| allow rules | `allowed_tools` contains the tool: approved |

*Is the callback called?* No. The allow rule decided first.

??? question "Quick check: What would happen to this call if allowed_tools were empty?"

    It would reach the callback. In the lab, the callback denies everything except the change tool.

## Step 3: How does a hook deny a call?

!!! tip "Key idea"

    A PreToolUse hook reads the tool input and returns a decision in a fixed JSON shape.

!!! note "Definition: Matcher"

    A matcher is a pattern that selects which tools trigger a hook. For tool hooks it is matched against the tool name.

```python title="agent.py (excerpt): hook that blocks shipped orders"
async def block_shipped_orders(input_data, tool_use_id, context):
    order = ORDERS.get(input_data["tool_input"].get("order_id"), {})
    if order.get("status") == "shipped":
        return {"hookSpecificOutput": {"hookEventName": input_data["hook_event_name"],
                                       "permissionDecision": "deny",
                                       "permissionDecisionReason": "Order is already shipped."}}
    return {}
```

| Return value | Meaning |
|---|---|
| `permissionDecision: "deny"` with a reason | the call is blocked; Claude sees the reason |
| `{}` | no decision; the next checks apply |

*For order 42?* Denied by the hook. The person is never asked.

??? question "Quick check: Why does the hook return {} for order 43 instead of allow?"

    The change must still reach the callback, which asks a person. An empty result passes it on.

## Step 4: How does the callback ask a person?

!!! tip "Key idea"

    The callback gets the tool name and input. It returns an allow or a deny result, optionally with a message.

```python title="agent.py (excerpt): permission callback"
async def can_use_tool(tool_name, tool_input, context):
    if tool_name == CHANGE_TOOL and APPROVER["ask"](tool_name, tool_input):
        return PermissionResultAllow()
    return PermissionResultDeny(message=f"{tool_name} was not approved.")
```

| Call `change_delivery_address(order_id="43", ...)` | Result |
|---|---|
| hooks | order 43 not shipped: `{}` |
| deny rules, mode, allow rules | no decision |
| callback, person says yes | `PermissionResultAllow()`: the tool runs |
| callback, person says no | `PermissionResultDeny(...)`: Claude sees the message |

*What should the person see?* The full input: order, new address and request ID. A bare tool name invites blind approval.

??? question "Quick check: Why does the callback deny every other tool by default?"

    Unknown calls should not run. Deny by default is safer than allow by default.

## Step 5: What does a tool return, and how does the run end?

!!! tip "Key idea"

    A tool returns content blocks and an error flag. The run ends with a result message that includes the cost.

| Tool result | Python return value |
|---|---|
| success | `{"content": [{"type": "text", "text": "Order 43: in packing, ..."}]}` |
| expected failure | the same shape with `"is_error": True` |

*Does the Python decorator forward structured output?* No. The documentation states that it forwards only `content` and `is_error`.

The run sends messages while it works: assistant messages with text and tool calls, then a final `ResultMessage`. The run also stops when it reaches `max_turns` or `max_budget_usd`.

??? question "Quick check: Why return is_error for an unknown order instead of raising an exception?"

    Claude sees the error text and can ask the customer to check the number.

## Putting it together

| Call | Decided by | Outcome |
|---|---|---|
| read order 43 | allow rule | runs without asking |
| change order 42 | hook | denied: shipped |
| change order 43 | callback with a person | runs if approved |
| Bash (if requested) | not available: `tools=[]` | Claude cannot call it |

*What did the trace show?* Each control has its place in a fixed order; code decides, not the model.

**You can now:**

- list the order of hooks, deny rules, mode, allow rules and callback
- trace why an allowed read never reaches the callback
- write a PreToolUse hook that denies with a reason
- write a callback that asks a person and denies by default
- describe tool results and how a run ends

## Check your understanding

??? question "1. Which check runs before deny rules?"

    Hooks.

??? question "2. When is can_use_tool called?"

    Only when no hook, rule or mode has decided the call.

??? question "3. Spot the mistake: 'We use bypassPermissions and an allowed_tools list, so only listed tools run.'"

    Allow rules do not limit bypassPermissions. Use deny rules or hooks, or another mode.

??? question "4. What does a hook return to pass a call on without a decision?"

    An empty dictionary.

??? question "5. Which keys does a hook use to deny a call?"

    `hookSpecificOutput` with `hookEventName`, `permissionDecision: "deny"` and `permissionDecisionReason`.

??? question "6. Which two settings end a run before the task is done?"

    `max_turns` and `max_budget_usd`.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: build the agent with tests in [Level 4](../04-build/index.md).

## Sources

Checked 2026-12-13 against claude-agent-sdk 0.2.193 for Python. The hooks page was read only in part.

- [Claude Agent SDK: Permissions](https://code.claude.com/docs/en/agent-sdk/permissions)
- [Claude Agent SDK: Hooks](https://code.claude.com/docs/en/agent-sdk/hooks)
- [Claude Agent SDK: Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)
