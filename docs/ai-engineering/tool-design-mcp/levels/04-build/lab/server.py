"""MCP server that exposes the Order Service to agents (lab for Tool design and MCP, Level 4)."""
import re
from typing import TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

import orders

mcp = MCPServer("order-service")
ORDER_ID = re.compile(r"^\d{1,3}$")


class OrderStatus(TypedDict):
    order_id: str
    status: str


class AddressChange(TypedDict):
    order_id: str
    address: str
    changed: bool


def check_order_id(order_id: str) -> dict:
    """Validate the input and return the order, or raise an error text the model can act on."""
    if not ORDER_ID.match(order_id):
        raise ToolError(f"Invalid order_id '{order_id}'. Use 1 to 3 digits, for example '42'.")
    order = orders.get(order_id)
    if order is None:
        raise ToolError(f"Order {order_id} not found. Ask the customer to check the number.")
    return order


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_order_status(order_id: str) -> OrderStatus:
    """Return the shipping status of one order. Use it when a customer asks where an order is."""
    order = check_order_id(order_id)
    return {"order_id": order_id, "status": order["status"]}


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=True))
def change_delivery_address(order_id: str, new_address: str, request_id: str) -> AddressChange:
    """Change the delivery address of an order that is not shipped yet.

    request_id must be unique per customer request. Repeating a call with the same
    request_id returns the first result and changes nothing again.
    """
    if request_id in orders.CHANGES:
        return orders.CHANGES[request_id]
    order = check_order_id(order_id)
    if order["status"] == "shipped":
        raise ToolError(f"Order {order_id} is already shipped. The address can no longer change.")
    order["address"] = new_address
    result = {"order_id": order_id, "address": new_address, "changed": True}
    orders.CHANGES[request_id] = result
    return result


@mcp.resource("order://{order_id}")
def order_record(order_id: str) -> str:
    """Read-only view of one order for the host application."""
    order = check_order_id(order_id)
    return f"Order {order_id}: {order['status']}, deliver to {order['address']}"


if __name__ == "__main__":
    mcp.run()  # stdio transport: the host starts this file as a subprocess
