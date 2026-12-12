# Agent Operations: Build

## What you will build

You build a small runner for agent steps in plain Python. It enforces a budget and retries transient errors with backoff. It saves a checkpoint after each step and resumes after a crash. It also validates model decisions before the program acts on them. Tests simulate overloads, loops, a crash and bad output, so you need no API key.

!!! tip "Key idea"

    Put the safety nets in one small, tested runner. Then every agent step gets them, not only the ones someone remembered.

## Overview

```mermaid
flowchart TD
    S1[1. Budget<br/>per task] --> S2[2. Retries with<br/>backoff]
    S2 --> S3[3. Checkpoint<br/>and resume]
    S3 --> S4[4. Validate<br/>decisions]
```

*How do the stages build on each other?* All parts live in `runner.py` and can wrap the steps of any agent loop.

**Your path through this lesson** (45 minutes)

1. How do I enforce a budget? (10 min)
2. How do I retry only transient errors? (12 min)
3. How do I resume after a crash? (13 min)
4. How do I validate a model decision? (10 min)

You need [Level 2](../02-trace/index.md), Python 3.11 or later and basic Python. **Lab used in this lesson:** `lab/` in this folder.

Set up once, from a local copy of this repository:

```sh title="Terminal: set up and test the lab"
cd docs/ai-engineering/agent-operations/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

On 2026-12-12 with Python 3.12 the result was `6 passed`.

## Step 1: How do I enforce a budget?

!!! tip "Key idea"

    Charge the budget after each model turn. Raise a clear exception when a limit is passed.

```python title="runner.py (excerpt): budget"
@dataclass
class Budget:
    max_turns: int = 15
    max_tokens: int = 200_000
    turns: int = 0
    tokens: int = 0

    def charge(self, tokens: int) -> None:
        self.turns += 1
        self.tokens += tokens
        if self.turns > self.max_turns or self.tokens > self.max_tokens:
            raise BudgetExceeded(f"turns={self.turns} tokens={self.tokens}")
```

| Test | Shows |
|---|---|
| `test_budget_stops_a_loop` | the fourth turn of a 3-turn budget raises `BudgetExceeded` |
| `test_token_budget` | one very large turn also stops the run |

*Where do the token numbers come from in a real loop?* From `usage` in each model response.

??? question "Quick check: Who catches BudgetExceeded, and what does it do?"

    The agent loop. It stops the run, tells the customer that a person will help, and logs the event.

## Step 2: How do I retry only transient errors?

!!! tip "Key idea"

    Retry one error type with growing waits. Let every other error pass through at once.

```python title="runner.py (excerpt): retries with backoff and jitter"
def with_retries(call, attempts=4, base=0.5, sleep=time.sleep, rng=random.random):
    for attempt in range(attempts):
        try:
            return call()
        except TransientError:
            if attempt == attempts - 1:
                raise
            sleep(base * 2 ** attempt * (0.5 + rng()))
```

| Test | Shows |
|---|---|
| `test_retry_succeeds_after_transient_errors` | two 529 errors, then success; waits 0.5 s and 1.0 s |
| `test_retry_gives_up_and_does_not_retry_other_errors` | gives up after 4 tries; a `ValueError` runs only once |

*Why are `sleep` and `rng` parameters?* The tests pass fakes, so they run fast and give the same waits every time.

!!! warning "Use this for your own calls"

    The Claude SDK already retries model calls. Use a helper like this for tool backends and other services without built-in retries.

??? question "Quick check: With rng() = 0.5, what is the third wait?"

    0.5 × 2² × 1.0 = 2.0 seconds.

## Step 3: How do I resume after a crash?

!!! tip "Key idea"

    Save the list of finished steps after each step, atomically. On start, load it and skip what is done.

```python title="runner.py (excerpt): checkpoint and resume"
def save(self, folder: Path) -> None:
    path = Path(folder) / f"{self.task_id}.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(asdict(self)))
    tmp.replace(path)  # atomic: a crash never leaves half a file

def run_steps(task_id, steps, folder):
    cp = Checkpoint.load(folder, task_id)
    for name, step in steps.items():
        if name in cp.done_steps:
            continue
        cp.results[name] = step()
        cp.done_steps.append(name)
        cp.save(folder)
    return cp.results
```

| `test_resume_after_crash_skips_done_steps` | Result |
|---|---|
| first run: `change` runs, `notify` crashes | checkpoint holds `done_steps = ["change"]` |
| second run | `change` is skipped, `notify` runs |
| final check | `runs == ["change", "notify"]`: the change ran once |

*What if the crash happens after the change but before the save?* The change runs again. Only an idempotent tool makes that safe.

??? question "Quick check: Why write to a .tmp file and then rename it?"

    The rename replaces the file in one step. A crash leaves either the old or the new checkpoint, never half of one.

## Step 4: How do I validate a model decision?

!!! tip "Key idea"

    Parse the JSON, allow only known actions, and check the values. Raise an error instead of guessing.

```python title="runner.py (excerpt): validate a decision"
ALLOWED_ACTIONS = {"reply", "escalate", "change_address"}

def validate_decision(raw: str) -> dict:
    data = json.loads(raw)
    if data.get("action") not in ALLOWED_ACTIONS:
        raise ValueError(f"unknown action {data.get('action')!r}")
    if data["action"] == "change_address" and not str(data.get("order_id", "")).isdigit():
        raise ValueError("change_address needs a numeric order_id")
    return data
```

| Input in `test_validate_decision` | Result |
|---|---|
| `{"action": "reply", ...}` | accepted |
| `{"action": "refund"}` | `ValueError`: unknown action |
| order ID `43; DROP` | `ValueError`: not numeric |
| `Sure! Here is the JSON:` | `ValueError` from the JSON parser |

*Why does the parser error count as `ValueError`?* Python's `json.JSONDecodeError` is a subclass of `ValueError`, so one `except` handles all cases.

??? question "Quick check: Validation passes for order 42, but order 42 belongs to another customer. Where is that checked?"

    In a rights check in code or in the Order Service. The validator checks format and values only.

## Putting it together

```mermaid
sequenceDiagram
    participant L as Agent loop
    participant R as runner.py
    participant M as Model API
    participant S as Checkpoint store
    L->>R: next step
    R->>M: call with retries
    M-->>R: decision and usage
    R->>R: charge budget, validate decision
    R->>S: save checkpoint
    R-->>L: result or controlled stop
```

*What did you build?* A tested runner that adds budgets, retries, checkpoints and validation to every step.

**You can now:**

- enforce turn and token budgets
- retry only transient errors with exponential backoff and jitter
- save atomic checkpoints and resume without repeating steps
- validate model decisions before acting
- test these controls without a real model

## Check your understanding

??? question "1. Why does the budget raise an exception instead of returning False?"

    An exception cannot be ignored by mistake. The loop must handle it and stop in a controlled way.

??? question "2. Why must with_retries not catch every exception?"

    Errors like invalid requests will never succeed. Retrying them only wastes time and money.

??? question "3. Spot the mistake: 'The checkpoint is saved once at the end of the task.'"

    A crash in the middle loses all progress. Save after each step.

??? question "4. Which case does the checkpoint not cover, and what covers it?"

    A crash after a change but before the save. An idempotent tool with a request ID covers it.

??? question "5. Why make sleep and rng parameters of with_retries?"

    Tests can pass fakes, so they run fast and give the same result every time.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: host and run the agent in [Level 5](../05-operate/index.md).

## Sources

Checked 2026-12-12. The lab ran with Python 3.12: 6 tests passed.

- [Claude API: Errors](https://platform.claude.com/docs/en/api/errors)
- [Claude API: Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- [LangGraph: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
