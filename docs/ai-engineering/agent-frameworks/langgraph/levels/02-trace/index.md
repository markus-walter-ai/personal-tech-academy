# LangGraph: Trace

## What it is

Level 1 introduced state, nodes, edges and checkpoints. This level traces one real run of the address-change graph from the Level 4 lab. You see how the state grows step by step, and how a reducer combines updates. You also see how `interrupt` pauses the run, and how `Command(resume=...)` continues it. Finally, you see what happens on a retry and after a restart. All outputs come from LangGraph 1.3.3.

!!! tip "Key idea"

    A LangGraph run is a series of saved steps. Pausing, resuming and recovering all work by loading the last saved state.

## Overview

```mermaid
sequenceDiagram
    participant C as Caller
    participant G as Graph
    participant P as Checkpointer
    C->>G: invoke(request, thread req-7)
    G->>P: save after understand, lookup
    G-->>C: paused: __interrupt__ question
    C->>G: invoke(Command(resume=True), thread req-7)
    G->>P: load state, run approve again, then change
    G-->>C: final state with reply
```

*How many calls does the caller make?* Two: one that runs until the pause, and one that resumes it.

**Your path through this lesson** (40 minutes, no installation needed)

1. How does the state grow during a run? (8 min)
2. How does interrupt pause the run? (8 min)
3. What happens when the run resumes? (8 min)
4. How do retries and restarts behave? (8 min)
5. How do you inspect a thread? (8 min)

You need [Level 1](../01-understand/index.md) and [Agent Operations, Level 1](../../../../agent-operations/levels/01-understand/index.md).

**Example used in this lesson:** the request "Change order 43 to Hill Street 3" with thread ID `req-7`.

## Step 1: How does the state grow during a run?

!!! tip "Key idea"

    Each node returns updates. Normal fields are replaced; fields with a reducer are combined.

!!! note "Definition: Reducer"

    A reducer is a function that combines an old value and a new value of a state field. With `operator.add`, new list items are appended.

```python title="graph.py (excerpt): state with a reducer"
class State(TypedDict, total=False):
    request: str
    order_id: str
    new_address: str
    order_status: str
    approved: bool
    reply: str
    log: Annotated[list[str], operator.add]   # reducer: new items are appended
```

| After node | Update returned | `log` in the state |
|---|---|---|
| `understand` | `order_id`, `new_address`, `log: ["understand"]` | `["understand"]` |
| `lookup` | `order_status`, `log: ["lookup"]` | `["understand", "lookup"]` |

*What would happen to `log` without the reducer?* Each node would replace it, so only the last entry would remain.

??? question "Quick check: Two nodes run in parallel and both return log items. Why does the reducer matter here?"

    Both updates arrive in the same step. The reducer combines them; without it, LangGraph cannot merge two values for one field.

## Step 2: How does interrupt pause the run?

!!! tip "Key idea"

    `interrupt(value)` stops the run inside a node, saves the state, and returns the value to the caller.

```python title="graph.py (excerpt): approval node"
def approve(state: State) -> dict:
    answer = interrupt({"question": f"Change order {state['order_id']} to {state['new_address']}?"})
    return {"approved": bool(answer), "log": ["approve"]}
```

| What the caller receives (lab output) | Meaning |
|---|---|
| `result["__interrupt__"][0].value` = `{"question": "Change order 43 to Hill Street 3?"}` | the question to show the person |
| `app.get_state(cfg).next` = `("approve",)` | the run waits in `approve` |
| order 43 still at Lake Road 7 | nothing has changed yet |

*Where does the run wait?* Nowhere in memory. The state is saved; the process can even stop.

??? question "Quick check: The person answers after two days. What must the program keep?"

    Only the thread ID. The checkpointer holds the state.

## Step 3: What happens when the run resumes?

!!! tip "Key idea"

    On resume, the interrupted node runs again from its start. This time `interrupt` returns the resume value.

| Resume call | `interrupt(...)` returns | Next node |
|---|---|---|
| `Command(resume=True)` | `True` | `change` |
| `Command(resume=False)` | `False` | `cancelled` |

*Why does the node run again?* LangGraph saves state between nodes, not inside them. It replays the node, and `interrupt` gives back the stored answer.

!!! warning "Code before interrupt runs twice"

    A check of the lab showed: code placed before `interrupt` in the same node ran again on resume. Put side effects after `interrupt` or in another node, and make them idempotent.

??? question "Quick check: A node sends an email and then calls interrupt. What goes wrong on resume?"

    The email is sent a second time. Move the email to a node after the approval.

## Step 4: How do retries and restarts behave?

!!! tip "Key idea"

    A retry policy repeats a failing node. A checkpointer lets a new process continue a thread.

```python title="graph.py (excerpt): retry policy on the change node"
g.add_node("change", change, retry_policy=RetryPolicy(max_attempts=3, initial_interval=0.01,
                                                      retry_on=ConnectionError))
```

| Situation in the lab tests | Result |
|---|---|
| `change` fails twice with `ConnectionError` | third attempt succeeds; the run ends normally |
| a new graph object with the same checkpointer resumes `t4` | the run continues; like a restarted process |
| `change` repeats after a failure | the request ID (`thread_id`) prevents a second change |

*Why must `change` be idempotent even with the retry policy?* A failure can happen after the Order Service changed the address. The retry would change it again.

??? question "Quick check: Why does the lab retry only ConnectionError?"

    Other errors, such as a wrong order ID, will not succeed on a retry.

## Step 5: How do you inspect a thread?

!!! tip "Key idea"

    The checkpointer keeps a history of states per thread. You can read the current state and past states.

| Call | Shows |
|---|---|
| `app.get_state(cfg)` | current values and the next node |
| `app.get_state_history(cfg)` | all saved states of the thread, newest first |

*What is this useful for?* Debugging a run, showing progress to a user, and support for a customer case.

??? question "Quick check: A customer says their address change did not happen. What do you look at?"

    The thread's state history: did it reach change, cancelled or refuse, and what was the approval?

## Putting it together

| Moment | What LangGraph does |
|---|---|
| node returns updates | merge into state; reducers combine lists |
| `interrupt` | save state; return the question to the caller |
| resume with `Command` | load state; rerun the node; pass the answer |
| transient failure | retry policy repeats the node |
| restart | a new process continues the thread from the checkpointer |

*What did the trace show?* Pauses, retries and restarts all rely on saved state and idempotent side effects.

**You can now:**

- trace how node updates and reducers change the state
- explain how interrupt pauses a run and what the caller gets
- explain why the interrupted node runs again on resume
- configure a retry policy and keep side effects idempotent
- inspect a thread's current state and history

## Check your understanding

??? question "1. What does operator.add do as a reducer for a list field?"

    It appends the new items to the old list instead of replacing it.

??? question "2. What does the caller receive when the graph hits interrupt?"

    A result with `__interrupt__`, which holds the value passed to interrupt, such as the question.

??? question "3. Spot the mistake: 'We charge the customer's card in the approval node, just before interrupt.'"

    That code runs again on resume, so the card is charged twice. Charge after approval in a separate, idempotent node.

??? question "4. How does a restarted process continue a paused run?"

    It builds the graph with the same checkpointer and invokes it with the same thread ID and a resume command.

??? question "5. Why is a retry policy not enough to make a changing node safe?"

    The change may succeed before the error. The retry would repeat it, so the node must be idempotent.

??? question "6. Which call shows the next node of a paused run?"

    `app.get_state(cfg).next`.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: build and test the graph in [Level 4](../04-build/index.md).

## Sources

Checked 2026-12-12 against LangGraph 1.3.3. Outputs come from the lab run; the replay of the interrupted node was checked with a separate test script.

- [LangGraph: Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [LangGraph: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangGraph: Durable execution](https://docs.langchain.com/oss/python/langgraph/durable-execution)
- [LangGraph: Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
