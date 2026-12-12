"""A support agent on the Claude Agent SDK (lab for Claude Agent SDK, Level 4).

The tests call the tools, the hook and the permission callback directly, without a model.
`python agent.py "Where is order 43?"` runs a real session: it needs Claude Code and
credentials, and it costs money.
"""
import asyncio
import sys
from typing import Any

from claude_agent_sdk import (ClaudeAgentOptions, HookMatcher, PermissionResultAllow,
                              PermissionResultDeny, create_sdk_mcp_server, query, tool)

ORDERS = {"42": {"status": "shipped", "address": "Main Street 1"},
          "43": {"status": "in packing", "address": "Lake Road 7"}}
CHANGES: dict[str, str] = {}          # request_id -> new address


def text(message: str, error: bool = False) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": message}], "is_error": error}


@tool("get_order_status", "Return the status of one order. Use it when a customer asks about an order.",
      {"order_id": str})
async def get_order_status(args: dict[str, Any]) -> dict[str, Any]:
    order = ORDERS.get(args["order_id"])
    if order is None:
        return text(f"Order {args['order_id']} not found. Ask the customer to check the number.", True)
    return text(f"Order {args['order_id']}: {order['status']}, delivery to {order['address']}.")


@tool("change_delivery_address", "Change the address of an order that is not shipped yet.",
      {"order_id": str, "new_address": str, "request_id": str})
async def change_delivery_address(args: dict[str, Any]) -> dict[str, Any]:
    if args["request_id"] not in CHANGES:
        ORDERS[args["order_id"]]["address"] = args["new_address"]
        CHANGES[args["request_id"]] = args["new_address"]
    return text(f"Order {args['order_id']} will go to {CHANGES[args['request_id']]}.")


SERVER = create_sdk_mcp_server(name="orders", version="1.0.0",
                               tools=[get_order_status, change_delivery_address])
CHANGE_TOOL = "mcp__orders__change_delivery_address"


async def block_shipped_orders(input_data, tool_use_id, context):
    """PreToolUse hook: deny address changes for shipped orders, before any permission prompt."""
    order = ORDERS.get(input_data["tool_input"].get("order_id"), {})
    if order.get("status") == "shipped":
        return {"hookSpecificOutput": {"hookEventName": input_data["hook_event_name"],
                                       "permissionDecision": "deny",
                                       "permissionDecisionReason": "Order is already shipped."}}
    return {}


def ask_person(tool_name: str, tool_input: dict) -> bool:
    answer = input(f"Allow {tool_name} with {tool_input}? [y/N] ")
    return answer.strip().lower() == "y"


APPROVER = {"ask": ask_person}       # tests replace this with a fake


async def can_use_tool(tool_name, tool_input, context):
    """Called for tool calls that no hook, rule or mode has decided."""
    if tool_name == CHANGE_TOOL and APPROVER["ask"](tool_name, tool_input):
        return PermissionResultAllow()
    return PermissionResultDeny(message=f"{tool_name} was not approved.")


def options() -> ClaudeAgentOptions:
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


async def main(prompt: str) -> None:
    async for message in query(prompt=prompt, options=options()):
        print(type(message).__name__, getattr(message, "content", getattr(message, "result", "")))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "Where is order 43?"))
