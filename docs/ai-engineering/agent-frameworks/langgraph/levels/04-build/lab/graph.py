"""An address-change workflow as a LangGraph graph (lab for LangGraph, Level 4).

No model is needed: `understand` stands in for a model call that extracts the request.
"""
import operator
import re
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, RetryPolicy, interrupt

ORDERS = {"42": {"status": "shipped", "address": "Main Street 1"},
          "43": {"status": "in packing", "address": "Lake Road 7"}}
CHANGES: dict[str, str] = {}      # request_id -> new address (idempotency store)
FLAKY = {"failures_left": 0}      # lets tests simulate a transient backend error


class State(TypedDict, total=False):
    request: str
    order_id: str
    new_address: str
    order_status: str
    approved: bool
    reply: str
    log: Annotated[list[str], operator.add]   # reducer: new items are appended


def understand(state: State) -> dict:
    m = re.search(r"order (\d+) to (.+)", state["request"])
    return {"order_id": m.group(1), "new_address": m.group(2), "log": ["understand"]}


def lookup(state: State) -> dict:
    return {"order_status": ORDERS[state["order_id"]]["status"], "log": ["lookup"]}


def route_after_lookup(state: State) -> str:
    return "refuse" if state["order_status"] == "shipped" else "approve"


def approve(state: State) -> dict:
    answer = interrupt({"question": f"Change order {state['order_id']} to {state['new_address']}?"})
    return {"approved": bool(answer), "log": ["approve"]}


def change(state: State, config) -> dict:
    if FLAKY["failures_left"] > 0:
        FLAKY["failures_left"] -= 1
        raise ConnectionError("Order Service unavailable")
    request_id = config["configurable"]["thread_id"]
    if request_id not in CHANGES:
        ORDERS[state["order_id"]]["address"] = state["new_address"]
        CHANGES[request_id] = state["new_address"]
    return {"reply": f"Order {state['order_id']} will go to {state['new_address']}.", "log": ["change"]}


def refuse(state: State) -> dict:
    return {"reply": f"Order {state['order_id']} is already shipped. The address cannot change.",
            "log": ["refuse"]}


def cancelled(state: State) -> dict:
    return {"reply": "The address was not changed.", "log": ["cancelled"]}


def build(checkpointer=None):
    g = StateGraph(State)
    g.add_node("understand", understand)
    g.add_node("lookup", lookup)
    g.add_node("approve", approve)
    g.add_node("change", change, retry_policy=RetryPolicy(max_attempts=3, initial_interval=0.01,
                                                          retry_on=ConnectionError))
    g.add_node("refuse", refuse)
    g.add_node("cancelled", cancelled)
    g.add_edge(START, "understand")
    g.add_edge("understand", "lookup")
    g.add_conditional_edges("lookup", route_after_lookup, ["refuse", "approve"])
    g.add_conditional_edges("approve", lambda s: "change" if s["approved"] else "cancelled",
                            ["change", "cancelled"])
    for node in ("change", "refuse", "cancelled"):
        g.add_edge(node, END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


if __name__ == "__main__":
    app = build()
    cfg = {"configurable": {"thread_id": "req-7"}}
    print(app.invoke({"request": "Change order 43 to Hill Street 3"}, cfg)["__interrupt__"])
    print(app.invoke(Command(resume=True), cfg)["reply"])
