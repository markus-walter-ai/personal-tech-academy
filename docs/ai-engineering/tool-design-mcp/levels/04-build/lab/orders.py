"""A tiny in-memory stand-in for the Order Service of the reference system."""

ORDERS = {
    "42": {"status": "shipped", "address": "Main Street 1, Springfield"},
    "43": {"status": "in packing", "address": "Lake Road 7, Shelbyville"},
}
CHANGES: dict[str, dict] = {}  # request_id -> result of an address change


def get(order_id: str) -> dict | None:
    return ORDERS.get(order_id)
