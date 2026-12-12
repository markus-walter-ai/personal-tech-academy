"""Context management for an agent loop (lab for Context engineering, Level 4).

Messages use the Claude Messages API shape: {"role": ..., "content": str | list[block]}.
"""
import json
from pathlib import Path

CHARS_PER_TOKEN = 4  # rough rule of thumb; use the token counting API for real numbers


def estimate_tokens(messages: list[dict]) -> int:
    """Rough token estimate: characters of the JSON form divided by 4."""
    return len(json.dumps(messages)) // CHARS_PER_TOKEN


def _tool_results(message: dict) -> list[dict]:
    content = message.get("content")
    if message["role"] != "user" or not isinstance(content, list):
        return []
    return [b for b in content if b.get("type") == "tool_result"]


def clear_old_tool_results(messages: list[dict], keep: int = 2) -> list[dict]:
    """Replace the content of all but the newest `keep` tool results with a short marker.

    The blocks stay, so every tool_use keeps its matching tool_result ID.
    """
    results = [b for m in messages for b in _tool_results(m)]
    old = results[:-keep] if keep else results
    cleared = {id(b) for b in old}
    out = []
    for m in messages:
        if not _tool_results(m):
            out.append(m)
            continue
        blocks = [dict(b, content="[cleared: result no longer needed]") if id(b) in cleared else b
                  for b in m["content"]]
        out.append({"role": m["role"], "content": blocks})
    return out


def safe_cut(messages: list[dict], keep_last: int) -> int:
    """Index where old history may be cut without separating a tool call from its result.

    The kept part must start with a user message that is not a tool result message.
    """
    cut = max(len(messages) - keep_last, 0)
    while cut < len(messages):
        m = messages[cut]
        if m["role"] == "user" and not _tool_results(m):
            return cut
        cut += 1
    return len(messages)


def compact(messages: list[dict], summarize, budget: int, keep_last: int = 4) -> list[dict]:
    """If the history is over budget, replace the old part with one summary message."""
    if estimate_tokens(messages) <= budget:
        return messages
    cut = safe_cut(messages, keep_last)
    if cut == 0:
        return messages
    summary = summarize(messages[:cut])
    head = {"role": "user", "content": f"Summary of the earlier conversation: {summary}"}
    tail = messages[cut:]
    if tail and tail[0]["role"] == "user":  # keep roles alternating
        tail = [{"role": "assistant", "content": "Understood."}] + tail
    return [head] + tail


class Notes:
    """Notes in a file: memory that survives compaction and new sessions."""

    def __init__(self, path: Path):
        self.path = Path(path)

    def add(self, line: str) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(line.rstrip() + "\n")

    def read(self) -> str:
        return self.path.read_text(encoding="utf-8") if self.path.exists() else ""


def cost_with_cache(prefix_tokens: int, requests: int, price_per_mtok: float,
                    write_factor: float = 1.25, read_factor: float = 0.1) -> tuple[float, float]:
    """Input cost of a repeated prefix without and with prompt caching (5-minute TTL factors)."""
    plain = prefix_tokens * requests * price_per_mtok / 1_000_000
    cached = prefix_tokens * (write_factor + read_factor * (requests - 1)) * price_per_mtok / 1_000_000
    return round(plain, 4), round(cached, 4)
