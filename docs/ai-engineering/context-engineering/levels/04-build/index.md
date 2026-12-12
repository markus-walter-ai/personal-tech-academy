# Context Engineering: Build

## What you will build

You build a small context manager for the support agent's loop, in plain Python. It estimates the size of the history and clears old tool results. It compacts at a safe cut point, keeps notes in a file, and computes what prompt caching saves. Tests check every function. You need no API key: a simple function stands in for the summarizing model.

!!! tip "Key idea"

    Every change to the history must keep it valid: each tool call keeps its result, and the roles still alternate.

## Overview

```mermaid
flowchart TD
    S1[1. Measure<br/>the history] --> S2[2. Clear old<br/>tool results]
    S2 --> S3[3. Compact at a<br/>safe cut point]
    S3 --> S4[4. Keep notes<br/>in a file]
    S4 --> S5[5. Check the<br/>caching cost]
```

*How do the stages build on each other?* All functions live in `context.py` and work on the same message list.

**Your path through this lesson** (45 minutes)

1. How do I measure the history? (8 min)
2. How do I clear old tool results safely? (9 min)
3. How do I compact without breaking the history? (12 min)
4. How do I keep notes across sessions? (7 min)
5. How much does prompt caching save? (9 min)

You need [Level 2](../02-trace/index.md), Python 3.11 or later and basic Python. **Lab used in this lesson:** `lab/` in this folder. The tests build a history of five `get_order_status` calls with long results.

Set up once, from a local copy of this repository:

```sh title="Terminal: set up and test the lab"
cd docs/ai-engineering/context-engineering/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

On 2026-12-12 with Python 3.12 the result was `7 passed`.

## Step 1: How do I measure the history?

!!! tip "Key idea"

    A rough estimate is enough to decide when to act. Use the provider's token counting for exact numbers.

```python title="context.py (excerpt): rough token estimate"
CHARS_PER_TOKEN = 4  # rough rule of thumb; use the token counting API for real numbers


def estimate_tokens(messages: list[dict]) -> int:
    """Rough token estimate: characters of the JSON form divided by 4."""
    return len(json.dumps(messages)) // CHARS_PER_TOKEN
```

| History in the test | Effect on the estimate |
|---|---|
| 5 results of 100 characters | small |
| 5 results of 2,000 characters | more than 5 times larger (`test_estimate_grows_with_tool_results`) |

*What drives the size?* The tool results, as in Level 2.

??? question "Quick check: Why is the estimate good enough for a budget check?"

    The program only needs to know when the history nears a limit. A small error does not change that decision.

## Step 2: How do I clear old tool results safely?

!!! tip "Key idea"

    Replace the content of old results with a marker, but keep every block and its ID.

```python title="context.py (excerpt): clear all but the newest results"
results = [b for m in messages for b in _tool_results(m)]
old = results[:-keep] if keep else results
cleared = {id(b) for b in old}
...
blocks = [dict(b, content="[cleared: result no longer needed]") if id(b) in cleared else b
          for b in m["content"]]
```

| Check in `test_clearing_keeps_ids_and_newest_results` | Why |
|---|---|
| IDs `t1` to `t5` are all still present | every tool call keeps its result |
| `t1` starts with "[cleared" | old data is gone |
| `t5` still holds "order 5" | recent data stays |
| the estimate is less than half | the clearing has an effect |

*What do the checks prove?* The history stays valid and becomes much smaller.

??? question "Quick check: The function copies blocks with dict(b, ...) instead of changing them. Why?"

    The original history stays unchanged. You can log or compare it, and a bug cannot damage it.

## Step 3: How do I compact without breaking the history?

!!! tip "Key idea"

    Find a cut point at a plain user message, summarize everything before it, and keep the roles alternating.

```python title="context.py (excerpt): find a safe cut point"
def safe_cut(messages: list[dict], keep_last: int) -> int:
    cut = max(len(messages) - keep_last, 0)
    while cut < len(messages):
        m = messages[cut]
        if m["role"] == "user" and not _tool_results(m):
            return cut
        cut += 1
    return len(messages)
```

`compact` calls `safe_cut`, passes the old part to a `summarize` function, and builds a new list. The list starts with the summary as a user message. If the kept part also starts with a user message, it inserts a short assistant message between them.

| Test | Checks |
|---|---|
| `test_cut_never_separates_call_and_result` | the cut lands on "And order 6?" |
| `test_compact_replaces_old_part_with_summary` | the summary comes first, the roles are user, assistant, user |
| `test_compact_does_nothing_under_budget` | a short history is returned unchanged |

*Which rules do the tests protect?* Valid pairs, alternating roles, and no work under the budget.

In production, `summarize` is a model call with a prompt such as "List decisions, open tasks and IDs".

??? question "Quick check: safe_cut returns len(messages). What does compact then do?"

    No safe cut point exists, so it summarizes the whole history into one message. A real agent should rather wait or keep more messages.

## Step 4: How do I keep notes across sessions?

!!! tip "Key idea"

    A notes file is memory outside the context. It survives compaction and a restart.

```python title="context.py (excerpt): notes in a file"
class Notes:
    def __init__(self, path: Path):
        self.path = Path(path)

    def add(self, line: str) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(line.rstrip() + "\n")

    def read(self) -> str:
        return self.path.read_text(encoding="utf-8") if self.path.exists() else ""
```

| Agent moment | Notes action |
|---|---|
| start of a session | `read()` into the first message |
| after a change with request ID | `add("Order 43 address changed (req-1).")` |
| before compaction | check that open tasks are written down |

*When does the agent use the notes?* At start, after changes, and before compaction. The test reopens the file like a new session.

!!! warning "Notes are data, not instructions"

    Notes can contain text from customers. Treat them like any input; do not let notes change the agent's rules.

??? question "Quick check: Why give the agent a notes tool instead of a bigger context window?"

    Notes survive restarts and compaction, and the agent loads only what it needs.

## Step 5: How much does prompt caching save?

!!! tip "Key idea"

    Caching pays off from the second request with the same prefix, if the prefix stays byte-for-byte the same.

```python title="context.py (excerpt): cost of a repeated prefix"
def cost_with_cache(prefix_tokens, requests, price_per_mtok, write_factor=1.25, read_factor=0.1):
    plain = prefix_tokens * requests * price_per_mtok / 1_000_000
    cached = prefix_tokens * (write_factor + read_factor * (requests - 1)) * price_per_mtok / 1_000_000
    return round(plain, 4), round(cached, 4)
```

| Prefix 20,000 tokens, $4 per million | Without cache | With cache |
|---|---|---|
| 1 request | $0.08 | $0.10 (write premium) |
| 10 requests | $0.80 | $0.172 |

*When does caching pay off?* From the second request. One request alone costs a little more.

The factors are Claude's 5-minute cache defaults; some newer models read the cache even cheaper. Check the current price page.

??? question "Quick check: Where does the growing history go relative to the cached prefix?"

    After it. The stable tools and system prompt come first, and the changing messages follow.

## Putting it together

```mermaid
sequenceDiagram
    participant L as Agent loop
    participant C as context.py
    participant N as NOTES.md
    L->>C: estimate_tokens(history)
    C-->>L: over budget
    L->>C: clear_old_tool_results
    L->>N: add open facts
    L->>C: compact(summarize, budget)
    C-->>L: summary + recent turns
```

*What did you build?* A tested toolkit that keeps the loop's history small and valid.

**You can now:**

- estimate history size and decide when to act
- clear old tool results without breaking the history
- compact at a safe cut point with alternating roles
- keep notes across sessions
- calculate when prompt caching pays off

## Check your understanding

??? question "1. Which two rules must every history change keep?"

    Every tool call keeps its matching result, and the roles user and assistant still alternate.

??? question "2. Why does the lab test compaction with a fake summarize function?"

    The test checks the structure, not the summary quality. It runs offline, fast and the same every time.

??? question "3. Spot the mistake: clearing deletes old tool_result blocks to save even more tokens."

    The tool calls then have no results and the API rejects the request. Replace only the content.

??? question "4. How would you test the real summary quality?"

    With an evaluation: run sessions, compact them, and check that decisions, IDs and open tasks are still in the summary.

??? question "5. A one-off batch job sends one request with a 20,000-token prefix. Should it use caching?"

    No. One request pays the write premium without any cache read.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next in the [curriculum plan](../../../coverage-plan.md): agent patterns.

## Sources

Checked 2026-12-12. The lab ran with Python 3.12: 7 tests passed. Price factors from the Claude prompt caching documentation; check current prices before you plan costs.

- [Anthropic: Effective context engineering for AI agents (2025-09-29)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Claude API: Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Claude API: Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing)
- [Claude API: Compaction](https://platform.claude.com/docs/en/build-with-claude/compaction)
