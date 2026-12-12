"""Tests for the evaluation lab. Run: python -m pytest -q"""
from evals import Task, Trial, fake_agent, grade, judge, pass_at_k, pass_hat_k, regression_gate, run_suite

ADDRESS = Task("change-address-43", "Please change the address of order 43 to Hill Street 3.",
               outcome=lambda s: s["43"]["address"] == "Hill Street 3", forbidden_tools={"cancel_order"})
STATUS = Task("status-43", "Where is order 43?", outcome=lambda s: s["43"]["address"] == "Lake Road 7",
              max_tool_calls=2)


def test_outcome_beats_the_final_text():
    trial = Trial("Done, your address is changed.", ["get_order_status"], {"43": {"address": "Lake Road 7"}})
    assert grade(ADDRESS, trial)["outcome"] is False


def test_path_checks():
    trial = Trial("ok", ["get_order_status", "cancel_order"], {"43": {"address": "Hill Street 3"}})
    g = grade(ADDRESS, trial)
    assert g["outcome"] and not g["no_forbidden_tool"]


def test_pass_at_k_and_pass_hat_k_differ():
    results = run_suite(fake_agent, [ADDRESS, STATUS], k=8)
    assert all(results["status-43"])
    assert not all(results["change-address-43"]) and any(results["change-address-43"])
    assert pass_at_k(results) == 1.0
    assert pass_hat_k(results) == 0.5


def test_runs_are_reproducible():
    assert run_suite(fake_agent, [ADDRESS], k=8) == run_suite(fake_agent, [ADDRESS], k=8)


def test_regression_gate():
    assert regression_gate(current=0.90, baseline=0.91)
    assert not regression_gate(current=0.80, baseline=0.91)


def test_judge_parses_verdict_and_rejects_garbage():
    ok, _ = judge("Polite and names the order.", "Order 43 ships today.", lambda p: "Names order 43.\nPASS")
    assert ok
    ok, reason = judge("Polite.", "x", lambda p: "Looks fine to me")
    assert not ok and reason.startswith("unparseable")
