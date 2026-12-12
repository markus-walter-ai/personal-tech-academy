# Agent Operations: Trace

## What it is

Level 1 named the controls that keep an agent reliable. This level traces them in action, one request at a time. You follow a model call that fails and is retried, and a burst of traffic that hits a rate limit. You also follow a task that crashes and resumes, and a model decision that fails validation. Finally, you see how streaming keeps the customer informed during long runs.

!!! tip "Key idea"

    Each control has a precise rule: when it acts, what it waits for, and what it gives back.

## Overview

```mermaid
flowchart TD
    R[Retry with<br/>backoff and jitter] --> L[Rate limits:<br/>headers and queues]
    L --> C[Checkpoint<br/>and resume]
    C --> V[Validate output<br/>before acting]
```

*Do the controls replace each other?* No. Each one handles a different failure, and they work together.

**Your path through this lesson** (40 minutes, no installation needed)

1. How does a retry with backoff run? (8 min)
2. What happens at a rate limit? (8 min)
3. How does a task resume after a crash? (8 min)
4. How does output validation run? (8 min)
5. How do you keep the user informed during a long run? (8 min)

You need [Level 1](../01-understand/index.md) and [Tool Design and MCP, Level 2](../../../tool-design-mcp/levels/02-trace/index.md).

**Example used in this lesson:** the support agent changes the address of order 43 and then notifies the customer.

## Step 1: How does a retry with backoff run?

!!! tip "Key idea"

    Wait longer after each failed try. Add a random part, so that many clients do not retry at the same moment.

!!! note "Definition: Exponential backoff with jitter"

    Exponential backoff doubles the wait after each failed try. Jitter adds a random part to each wait.

| Try | Result | Wait before next try (base 0.5 s) |
|---|---|---|
| 1 | 529 overloaded | about 0.5 s |
| 2 | 529 overloaded | about 1 s |
| 3 | success | none |

*Why the random part?* Without it, thousands of clients that failed together retry together and overload the service again.

!!! warning "One retry layer only"

    The Claude SDKs retry transient errors by default (`max_retries`, default 2). Configure that setting instead of adding your own loop around it.

??? question "Quick check: After 4 failed tries, what should the agent do?"

    Stop retrying, report the failure, and hand over or ask the customer to try later. Endless retries waste time.

## Step 2: What happens at a rate limit?

!!! tip "Key idea"

    A rate limit caps requests and tokens per minute. Read the limit headers and slow down before you hit it.

| Limit type | Claude API header family |
|---|---|
| requests per minute | `anthropic-ratelimit-requests-*` |
| input tokens per minute | `anthropic-ratelimit-input-tokens-*` |
| output tokens per minute | `anthropic-ratelimit-output-tokens-*` |

*What do the headers tell you?* The limit, what remains, and when it refills (`-limit`, `-remaining`, `-reset`).

At a sales event, 300 sessions start in one minute. Without control, many get 429 errors. A queue in front of the agent lets sessions wait briefly instead of failing. A 429 can also mean that the monthly spend cap is reached; then waiting does not help.

??? question "Quick check: Why can token limits be hit before request limits for agents?"

    Agent requests carry long histories and tool results. A few large requests use many tokens.

## Step 3: How does a task resume after a crash?

!!! tip "Key idea"

    The runner saves a checkpoint after each step. A restart reads it and skips the finished steps.

```mermaid
sequenceDiagram
    participant R as Runner
    participant S as Checkpoint store
    participant O as Order Service
    R->>O: change address, request_id req-7
    O-->>R: changed
    R->>S: save: done = [change]
    Note over R: process crashes before notify
    R->>S: restart: load checkpoint
    R->>O: notify customer (change is skipped)
```

*What prevents a double change?* The checkpoint says "change" is done. If the crash came before the save, the request ID makes the repeat harmless.

!!! note "Definition: Durable execution"

    Durable execution stores a task's progress. The task survives crashes and restarts and continues where it stopped.

Frameworks offer this: for example, LangGraph saves graph state with a checkpointer. Workflow engines such as Temporal also provide durable execution.

??? question "Quick check: Why must the checkpoint be written in one atomic step?"

    A crash during writing could leave half a file. An atomic write keeps either the old or the new checkpoint.

## Step 4: How does output validation run?

!!! tip "Key idea"

    Parse, check the format, check the values, then act. Anything that fails is rejected, never guessed.

| Model output | Parse | Check | Result |
|---|---|---|---|
| `{"action": "change_address", "order_id": "43"}` | ok | ok | run |
| `{"action": "change_address", "order_id": "43; DROP"}` | ok | order ID not numeric | reject |
| `{"action": "refund"}` | ok | unknown action | reject |
| `Sure! Here is the JSON:` | fails | – | reject |

*What happens after a rejection?* The program asks the model again with the error, at most once or twice, or hands over.

Structured outputs in the Claude API (`output_config.format`, or `strict: true` on tools) make format errors rare. Value and rights checks stay in your code.

??? question "Quick check: Why include the validation error in the retry message to the model?"

    The model can correct the specific mistake instead of guessing what was wrong.

## Step 5: How do you keep the user informed during a long run?

!!! tip "Key idea"

    Stream progress to the user, so that a long run does not look like a hang.

| Without streaming | With streaming |
|---|---|
| the customer sees nothing for 40 seconds | the text appears as it is written |
| the customer reloads and starts a second session | the customer sees "Checking order 43..." |

*Does streaming make the agent faster?* No, but it shows progress early, and it avoids timeouts for long responses.

??? question "Quick check: A customer reloads the page during a run. What prevents a second address change?"

    The checkpoint of the first task and the idempotent tool with the same request ID.

## Putting it together

| Failure | Control and its rule |
|---|---|
| 529 overloaded | retry with backoff and jitter; at most a few tries |
| burst of traffic | read limit headers; queue sessions |
| crash in the middle | checkpoint after each step; idempotent changes |
| invalid output | parse, check, reject, ask again once |

*What did the trace show?* Every control is a small rule in code; together they make failures survivable.

**You can now:**

- trace a retry with exponential backoff and jitter
- read rate limit headers and queue bursts
- resume a task from a checkpoint without repeating changes
- validate model output in four steps
- explain why streaming helps long runs

## Check your understanding

??? question "1. Why does backoff double the wait, and why add jitter?"

    Doubling gives a busy service more time. Jitter spreads the retries of many clients.

??? question "2. Name the three parts of the Claude rate limit headers for one limit."

    `-limit`, `-remaining` and `-reset`.

??? question "3. Spot the mistake: 'On 429 we retry at once, as often as needed.'"

    Retrying at once makes the overload worse. Wait with backoff and limit the tries; check whether a spend cap was reached.

??? question "4. What is durable execution?"

    Storing a task's progress so that it survives crashes and restarts and continues where it stopped.

??? question "5. Why reject unparseable output instead of guessing?"

    A guess can trigger the wrong action. A rejection is safe and can be retried.

??? question "6. Which two mechanisms together prevent a double change after a crash?"

    The checkpoint, which skips finished steps, and the idempotent tool with a request ID.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: build the runner with tests in [Level 4](../04-build/index.md).

## Sources

Checked 2026-12-12.

- [Claude API: Errors](https://platform.claude.com/docs/en/api/errors)
- [Claude API: Rate limits](https://platform.claude.com/docs/en/api/rate-limits)
- [Claude API: Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- [LangGraph: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
