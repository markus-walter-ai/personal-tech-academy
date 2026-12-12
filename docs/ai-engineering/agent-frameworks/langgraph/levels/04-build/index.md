# LangGraph: Build

## What you will build

You build the shop's address-change workflow as a LangGraph graph. It reads the request and looks up the order, then refuses shipped orders. For other orders it pauses for a person's approval and changes the address idempotently. A retry policy handles a flaky backend, and a checkpointer lets the run survive a restart. Tests check every path. You need no API key: a small function stands in for the model.

!!! tip "Key idea"

    Build the graph from small node functions, connect them with edges, and test each path with its own thread ID.

## Overview

```mermaid
flowchart TD
    S1[1. State<br/>and nodes] --> S2[2. Edges and<br/>conditions]
    S2 --> S3[3. Approval<br/>with interrupt]
    S3 --> S4[4. Retries and<br/>idempotency]
    S4 --> S5[5. Tests for<br/>every path]
```

*How do the stages build on each other?* Each stage adds to `graph.py`. The tests in `test_graph.py` cover all paths.

**Your path through this lesson** (45 minutes)

1. How do I define the state and nodes? (8 min)
2. How do I connect the nodes? (8 min)
3. How do I add an approval step? (10 min)
4. How do I make the change step robust? (9 min)
5. How do I test the graph? (10 min)

You need [Level 2](../02-trace/index.md), Python 3.10 or later and basic Python. **Lab used in this lesson:** `lab/` in this folder.

Set up once, from a local copy of this repository:

```sh title="Terminal: set up and test the lab"
cd docs/ai-engineering/agent-frameworks/langgraph/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

On 2026-12-12 with LangGraph 1.3.3 and Python 3.12 the result was `5 passed`.

## Step 1: How do I define the state and nodes?

!!! tip "Key idea"

    Nodes are plain functions that return only the fields they change.

```python title="graph.py (excerpt): two nodes"
def understand(state: State) -> dict:
    m = re.search(r"order (\d+) to (.+)", state["request"])
    return {"order_id": m.group(1), "new_address": m.group(2), "log": ["understand"]}


def lookup(state: State) -> dict:
    return {"order_status": ORDERS[state["order_id"]]["status"], "log": ["lookup"]}
```

| Node | In production |
|---|---|
| `understand` | a model call with structured output that extracts order ID and address |
| `lookup` | a call to the Order Service |

*Why a regular expression instead of a model here?* The lab runs offline. The graph does not care how the node computes its result.

??? question "Quick check: The model in understand returns an order ID like '43; DROP'. Where should that be caught?"

    In the node, by validating the output before returning it, as in Agent Operations.

## Step 2: How do I connect the nodes?

!!! tip "Key idea"

    Add the nodes, then fixed edges for the normal order and conditional edges for decisions.

```python title="graph.py (excerpt): edges"
g.add_edge(START, "understand")
g.add_edge("understand", "lookup")
g.add_conditional_edges("lookup", route_after_lookup, ["refuse", "approve"])
g.add_conditional_edges("approve", lambda s: "change" if s["approved"] else "cancelled",
                        ["change", "cancelled"])
for node in ("change", "refuse", "cancelled"):
    g.add_edge(node, END)
return g.compile(checkpointer=checkpointer or InMemorySaver())
```

| Path | Nodes in `log` |
|---|---|
| shipped order | understand, lookup, refuse |
| approved | understand, lookup, approve, change |
| refused by the person | understand, lookup, approve, cancelled |

*Why list the possible targets in `add_conditional_edges`?* LangGraph can then check the graph and draw it correctly.

??? question "Quick check: What does compile() add?"

    It checks the graph and attaches the checkpointer, and it returns a runnable app with invoke and get_state.

## Step 3: How do I add an approval step?

!!! tip "Key idea"

    Call `interrupt` in a node without side effects before it. Resume with `Command(resume=answer)` and the same thread ID.

```python title="test_graph.py (excerpt): pause and resume"
app = build()
first = app.invoke({"request": "Change order 43 to Hill Street 3"}, cfg("t2"))
assert "Change order 43" in first["__interrupt__"][0].value["question"]
assert app.get_state(cfg("t2")).next == ("approve",)
done = app.invoke(Command(resume=True), cfg("t2"))
assert done["log"] == ["understand", "lookup", "approve", "change"]
```

| Moment | Order 43 address |
|---|---|
| after the first `invoke` | Lake Road 7: nothing changed |
| after `Command(resume=True)` | Hill Street 3 |
| after `Command(resume=False)` | Lake Road 7 |

*What does a real application do between the two calls?* It shows the question to a person and stores the thread ID with the case.

??? question "Quick check: Why does the approve node contain only the interrupt and a return?"

    Code before interrupt runs again on resume. A node without side effects is safe to replay.

## Step 4: How do I make the change step robust?

!!! tip "Key idea"

    A retry policy handles transient failures. An idempotency store makes the repeat harmless.

```python title="graph.py (excerpt): idempotent change node"
def change(state: State, config) -> dict:
    if FLAKY["failures_left"] > 0:
        FLAKY["failures_left"] -= 1
        raise ConnectionError("Order Service unavailable")
    request_id = config["configurable"]["thread_id"]
    if request_id not in CHANGES:
        ORDERS[state["order_id"]]["address"] = state["new_address"]
        CHANGES[request_id] = state["new_address"]
    return {"reply": f"Order {state['order_id']} will go to {state['new_address']}.", "log": ["change"]}
```

| Part | Purpose |
|---|---|
| `RetryPolicy(max_attempts=3, retry_on=ConnectionError)` | repeat only transient failures |
| `thread_id` as request ID | one run changes the address at most once |
| `FLAKY` | lets the test simulate two failures |

*Where does the request ID live in production?* In the Order Service, stored with the change in one transaction.

??? question "Quick check: Why read the thread ID from config instead of the state?"

    The config identifies the run. Using it as the request ID ties the change to exactly one thread.

## Step 5: How do I test the graph?

!!! tip "Key idea"

    Test each path with a fresh thread ID and reset the fake backend before each test.

| Test | Path or feature |
|---|---|
| `test_shipped_order_is_refused_without_approval` | conditional edge to `refuse` |
| `test_graph_pauses_for_approval_and_resumes` | interrupt and resume |
| `test_refused_approval_changes_nothing` | resume with `False` |
| `test_state_survives_a_new_graph_object_with_the_same_checkpointer` | restart |

*What does the fifth test check?* `test_retry_policy_handles_a_transient_error`: two failures, then success.

!!! warning "In-memory saver only in tests"

    `InMemorySaver` loses all threads when the process ends. Production needs a database-backed checkpointer.

??? question "Quick check: Why use a different thread ID in every test?"

    Threads keep state. A shared ID would let one test continue another test's run.

## Putting it together

```mermaid
sequenceDiagram
    participant T as Test
    participant A as Compiled graph
    participant S as InMemorySaver
    participant O as Fake Order Service
    T->>A: invoke(request, thread t2)
    A->>S: save, pause at approve
    T->>A: invoke(Command(resume=True), thread t2)
    A->>O: change once (request ID t2)
    A-->>T: final state and reply
```

*What did you build?* A tested graph with routing, approval, retries, idempotency and resumable state.

**You can now:**

- write nodes as functions that return state updates
- connect nodes with fixed and conditional edges
- pause for approval with interrupt and resume with Command
- add a retry policy and an idempotent change step
- test every path of a graph with separate threads

## Check your understanding

??? question "1. Why do the nodes return only the fields that they change?"

    LangGraph merges updates into the state. Returning everything would risk overwriting fields by mistake.

??? question "2. What happens if the person never answers?"

    The thread stays paused in the checkpointer. The application should time out the case and inform the customer.

??? question "3. Spot the mistake: 'The change node retries on every exception.'"

    Permanent errors, such as an unknown order, would be retried for nothing. Retry only transient errors.

??? question "4. How would you replace the regular expression with a model?"

    Call the model in understand with structured output, validate the result, and return the same fields.

??? question "5. Why does the restart test build a new graph object?"

    It simulates a new process. The shared checkpointer shows that the state, not the object, carries the run.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Back to the overview: [AI Agent Frameworks](../../../index.md).

## Sources

Checked 2026-12-12. The lab ran with LangGraph 1.3.3 and Python 3.12: 5 tests passed.

- [LangGraph: Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [LangGraph: Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [LangGraph: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
