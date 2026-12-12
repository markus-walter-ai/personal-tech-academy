"""Tests for the context lab. Run: python -m pytest -q"""
from context import Notes, clear_old_tool_results, compact, cost_with_cache, estimate_tokens, safe_cut


def turn(n, result_text):
    return [
        {"role": "assistant", "content": [{"type": "tool_use", "id": f"t{n}", "name": "get_order_status",
                                           "input": {"order_id": str(n)}}]},
        {"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{n}", "content": result_text}]},
    ]


def history(turns=5, size=2000):
    msgs = [{"role": "user", "content": "Check my orders 1 to 5."}]
    for n in range(1, turns + 1):
        msgs += turn(n, f"order {n}: " + "x" * size)
    return msgs


def test_estimate_grows_with_tool_results():
    assert estimate_tokens(history(5, 2000)) > estimate_tokens(history(5, 100)) * 5


def test_clearing_keeps_ids_and_newest_results():
    cleared = clear_old_tool_results(history(), keep=2)
    results = [b for m in cleared if isinstance(m["content"], list) for b in m["content"] if b["type"] == "tool_result"]
    assert [b["tool_use_id"] for b in results] == ["t1", "t2", "t3", "t4", "t5"]
    assert results[0]["content"].startswith("[cleared")
    assert results[-1]["content"].startswith("order 5")
    assert estimate_tokens(cleared) < estimate_tokens(history()) / 2


def test_cut_never_separates_call_and_result():
    msgs = history() + [{"role": "assistant", "content": "Done."}, {"role": "user", "content": "And order 6?"}]
    cut = safe_cut(msgs, keep_last=4)
    assert msgs[cut] == {"role": "user", "content": "And order 6?"}


def test_compact_replaces_old_part_with_summary():
    msgs = history() + [{"role": "assistant", "content": "Done."}, {"role": "user", "content": "And order 6?"}]
    seen = []
    out = compact(msgs, summarize=lambda old: seen.append(len(old)) or "orders 1-5 checked, all shipped", budget=500)
    assert out[0]["content"].startswith("Summary of the earlier conversation: orders 1-5")
    assert out[-1]["content"] == "And order 6?"
    assert seen == [len(msgs) - 1]
    assert [m["role"] for m in out] == ["user", "assistant", "user"]


def test_compact_does_nothing_under_budget():
    msgs = history(1, 10)
    assert compact(msgs, summarize=lambda old: "unused", budget=10_000) is msgs


def test_notes_survive_a_new_session(tmp_path):
    Notes(tmp_path / "NOTES.md").add("Customer prefers email. Order 43 address changed (req-1).")
    assert "req-1" in Notes(tmp_path / "NOTES.md").read()


def test_caching_pays_off_from_the_second_request():
    plain, cached = cost_with_cache(prefix_tokens=20_000, requests=10, price_per_mtok=4.0)
    assert (plain, cached) == (0.8, 0.172)
    assert cost_with_cache(20_000, 1, 4.0)[1] > cost_with_cache(20_000, 1, 4.0)[0]
