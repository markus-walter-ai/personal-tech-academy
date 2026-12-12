"""Offline tests for the Claude Agent SDK lab. Run: python -m pytest -q"""
import asyncio

import pytest

import agent
from claude_agent_sdk import PermissionResultAllow, PermissionResultDeny


def run(coro):
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def reset():
    agent.ORDERS["43"]["address"] = "Lake Road 7"
    agent.CHANGES.clear()


def test_tools_are_registered_on_the_in_process_server():
    assert agent.SERVER["type"] == "sdk" and agent.SERVER["name"] == "orders"
    assert agent.get_order_status.name == "get_order_status"


def test_unknown_order_returns_a_tool_error():
    result = run(agent.get_order_status.handler({"order_id": "999"}))
    assert result["is_error"] and "not found" in result["content"][0]["text"]


def test_change_is_idempotent():
    args = {"order_id": "43", "new_address": "Hill Street 3", "request_id": "req-7"}
    run(agent.change_delivery_address.handler(args))
    agent.ORDERS["43"]["address"] = "Lake Road 7"           # someone else changed it back
    run(agent.change_delivery_address.handler(args))           # retry with the same ID
    assert agent.ORDERS["43"]["address"] == "Lake Road 7"     # no second change


def test_hook_denies_changes_to_shipped_orders():
    data = {"hook_event_name": "PreToolUse", "tool_name": agent.CHANGE_TOOL,
            "tool_input": {"order_id": "42", "new_address": "x", "request_id": "r"}}
    out = run(agent.block_shipped_orders(data, "tu1", None))
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    data["tool_input"]["order_id"] = "43"
    assert run(agent.block_shipped_orders(data, "tu2", None)) == {}


def test_permission_callback_asks_a_person(monkeypatch):
    monkeypatch.setitem(agent.APPROVER, "ask", lambda name, args: True)
    assert isinstance(run(agent.can_use_tool(agent.CHANGE_TOOL, {}, None)), PermissionResultAllow)
    monkeypatch.setitem(agent.APPROVER, "ask", lambda name, args: False)
    assert isinstance(run(agent.can_use_tool(agent.CHANGE_TOOL, {}, None)), PermissionResultDeny)
    assert isinstance(run(agent.can_use_tool("Bash", {"command": "rm -rf /"}, None)), PermissionResultDeny)


def test_options_limit_tools_turns_and_budget():
    o = agent.options()
    assert o.tools == [] and o.allowed_tools == ["mcp__orders__get_order_status"]
    assert o.max_turns == 8 and o.max_budget_usd == 0.50
    assert o.hooks["PreToolUse"][0].matcher == agent.CHANGE_TOOL
