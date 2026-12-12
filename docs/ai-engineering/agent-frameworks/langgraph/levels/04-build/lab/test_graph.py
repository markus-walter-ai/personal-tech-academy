"""Tests for the LangGraph lab. Run: python -m pytest -q"""
import pytest

import graph
from graph import Command, build


@pytest.fixture(autouse=True)
def reset():
    graph.ORDERS["43"]["address"] = "Lake Road 7"
    graph.CHANGES.clear()
    graph.FLAKY["failures_left"] = 0


def cfg(thread):
    return {"configurable": {"thread_id": thread}}


def test_shipped_order_is_refused_without_approval():
    out = build().invoke({"request": "Change order 42 to Hill Street 3"}, cfg("t1"))
    assert out["log"] == ["understand", "lookup", "refuse"]
    assert "already shipped" in out["reply"]


def test_graph_pauses_for_approval_and_resumes():
    app = build()
    first = app.invoke({"request": "Change order 43 to Hill Street 3"}, cfg("t2"))
    assert "Change order 43" in first["__interrupt__"][0].value["question"]
    assert app.get_state(cfg("t2")).next == ("approve",)
    assert graph.ORDERS["43"]["address"] == "Lake Road 7"      # nothing changed yet
    done = app.invoke(Command(resume=True), cfg("t2"))
    assert done["log"] == ["understand", "lookup", "approve", "change"]
    assert graph.ORDERS["43"]["address"] == "Hill Street 3"


def test_refused_approval_changes_nothing():
    app = build()
    app.invoke({"request": "Change order 43 to Hill Street 3"}, cfg("t3"))
    done = app.invoke(Command(resume=False), cfg("t3"))
    assert done["reply"] == "The address was not changed."
    assert graph.ORDERS["43"]["address"] == "Lake Road 7"


def test_state_survives_a_new_graph_object_with_the_same_checkpointer():
    saver = graph.InMemorySaver()
    build(saver).invoke({"request": "Change order 43 to Hill Street 3"}, cfg("t4"))
    done = build(saver).invoke(Command(resume=True), cfg("t4"))   # like a restarted process
    assert done["reply"] == "Order 43 will go to Hill Street 3."


def test_retry_policy_handles_a_transient_error():
    graph.FLAKY["failures_left"] = 2
    app = build()
    app.invoke({"request": "Change order 43 to Hill Street 3"}, cfg("t5"))
    assert app.invoke(Command(resume=True), cfg("t5"))["log"][-1] == "change"
    assert graph.FLAKY["failures_left"] == 0
