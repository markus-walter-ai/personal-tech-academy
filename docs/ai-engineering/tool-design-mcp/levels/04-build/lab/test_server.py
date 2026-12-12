"""Tests for the lab server. Run: python -m pytest -q"""
import asyncio

from mcp import Client

import orders
from server import mcp


def call(name, args):
    async def run():
        async with Client(mcp) as client:
            return await client.call_tool(name, args)
    return asyncio.run(run())


def test_lists_both_tools_with_descriptions():
    async def run():
        async with Client(mcp) as client:
            return (await client.list_tools()).tools
    tools = {t.name: t for t in asyncio.run(run())}
    assert set(tools) == {"get_order_status", "change_delivery_address"}
    assert "where an order is" in tools["get_order_status"].description
    assert tools["get_order_status"].input_schema["required"] == ["order_id"]


def test_status_of_known_order():
    result = call("get_order_status", {"order_id": "42"})
    assert not result.is_error
    assert result.structured_content == {"order_id": "42", "status": "shipped"}


def test_unknown_order_is_a_tool_error_the_model_can_read():
    result = call("get_order_status", {"order_id": "999"})
    assert result.is_error
    assert "not found" in result.content[0].text


def test_invalid_input_is_rejected():
    result = call("get_order_status", {"order_id": "42; DROP TABLE"})
    assert result.is_error
    assert "1 to 3 digits" in result.content[0].text


def test_address_change_is_idempotent():
    args = {"order_id": "43", "new_address": "Hill Lane 3, Ogdenville", "request_id": "req-1"}
    first = call("change_delivery_address", args)
    orders.ORDERS["43"]["address"] = "changed by someone else"
    second = call("change_delivery_address", args)  # retry with the same request_id
    assert first.structured_content == second.structured_content
    assert orders.ORDERS["43"]["address"] == "changed by someone else"  # not changed twice


def test_shipped_order_cannot_change():
    result = call("change_delivery_address", {"order_id": "42", "new_address": "X", "request_id": "req-2"})
    assert result.is_error
    assert "already shipped" in result.content[0].text


def test_host_can_start_the_server_over_stdio():
    import sys
    from pathlib import Path
    from mcp import StdioServerParameters

    params = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("server.py"))])

    async def run():
        async with Client(params) as client:
            return await client.call_tool("get_order_status", {"order_id": "43"})
    result = asyncio.run(run())
    assert result.structured_content == {"order_id": "43", "status": "in packing"}
