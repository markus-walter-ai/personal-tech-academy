"""Tests for the operations lab. Run: python -m pytest -q"""
import pytest

from runner import Budget, BudgetExceeded, TransientError, run_steps, validate_decision, with_retries


def test_budget_stops_a_loop():
    budget = Budget(max_turns=3)
    for _ in range(3):
        budget.charge(1000)
    with pytest.raises(BudgetExceeded):
        budget.charge(1000)


def test_token_budget():
    with pytest.raises(BudgetExceeded):
        Budget(max_tokens=5000).charge(6000)


def test_retry_succeeds_after_transient_errors():
    calls, waits = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise TransientError("529 overloaded")
        return "ok"

    assert with_retries(flaky, sleep=waits.append, rng=lambda: 0.5) == "ok"
    assert waits == [0.5, 1.0]  # exponential backoff


def test_retry_gives_up_and_does_not_retry_other_errors():
    with pytest.raises(TransientError):
        with_retries(lambda: (_ for _ in ()).throw(TransientError("429")), sleep=lambda s: None)
    calls = []
    with pytest.raises(ValueError):
        with_retries(lambda: calls.append(1) or (_ for _ in ()).throw(ValueError("400")), sleep=lambda s: None)
    assert len(calls) == 1


def test_resume_after_crash_skips_done_steps(tmp_path):
    runs = []
    crash = {"on": True}

    def notify():
        if crash["on"]:
            raise RuntimeError("process killed")
        runs.append("notify")
        return "sent"

    steps = {"change": lambda: runs.append("change") or "changed", "notify": notify}
    with pytest.raises(RuntimeError):
        run_steps("task-43", steps, tmp_path)
    crash["on"] = False
    assert run_steps("task-43", steps, tmp_path) == {"change": "changed", "notify": "sent"}
    assert runs == ["change", "notify"]  # the change ran only once


def test_validate_decision():
    assert validate_decision('{"action": "reply", "text": "hi"}')["action"] == "reply"
    with pytest.raises(ValueError):
        validate_decision('{"action": "refund"}')
    with pytest.raises(ValueError):
        validate_decision('{"action": "change_address", "order_id": "43; DROP"}')
    with pytest.raises(ValueError):
        validate_decision("Sure! Here is the JSON:")
