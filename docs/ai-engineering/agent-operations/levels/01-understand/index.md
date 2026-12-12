# Agent Operations: Understand

## What it is

A demo agent runs once on a laptop. A production agent runs thousands of times a day for real customers. Then new problems appear. The model API is busy, a loop runs too long, or the process crashes during a task. Sometimes the model returns text that the program cannot use. Agent operations is the set of controls that keep the agent reliable, affordable and predictable.

!!! tip "Key idea"

    An agent in production needs limits and safety nets around every step. Each step can fail or run too long.

## Overview

```mermaid
flowchart TD
    B[Budget:<br/>how much may it use?] --> R[Retries and timeouts:<br/>what if a call fails?]
    R --> C[Checkpoints:<br/>what if it crashes?]
    C --> V[Validation:<br/>is the output usable?]
```

*Which question comes first?* The budget. Every other control assumes that the run has a limit.

**Your path through this lesson** (30 minutes, no installation needed)

1. What goes wrong in production? (6 min)
2. Why does every task need a budget? (6 min)
3. How do you handle failed calls? (6 min)
4. What happens when the process crashes? (6 min)
5. Why validate model output? (6 min)

You need [The Agent Loop, Level 1](../../../agent-loop/levels/01-understand/index.md).

**Example used in this lesson:** the shop's support agent. It handles about 2,000 customer sessions per day with the *Order Service*.

## Step 1: What goes wrong in production?

!!! tip "Key idea"

    Most production problems are not wrong answers. They are slow, failed, endless or unusable runs.

| Problem | Support agent example |
|---|---|
| a call fails | the model API answers "overloaded" during a sales event |
| a run never ends | the agent calls `get_order_status` again and again |
| the process crashes | a deployment restarts the server during an address change |
| the output is unusable | the model returns prose where the program expects JSON |

*Which problem costs the most money?* The endless run. Each extra turn sends the whole growing history again.

??? question "Quick check: Why do these problems hardly appear in a demo?"

    A demo runs a few times under ideal conditions. Production has load, restarts and unusual requests.

## Step 2: Why does every task need a budget?

!!! tip "Key idea"

    A budget stops a run before it costs too much or takes too long. Reaching it is a normal outcome, not a crash.

!!! note "Definition: Budget"

    A budget is a limit per task on turns, tokens, money or time. When the run reaches it, the program stops the agent in a controlled way.

| Limit | Protects against |
|---|---|
| maximum turns | loops |
| maximum tokens | growing context and cost |
| maximum money per customer or day | cost attacks and bugs |
| maximum wall-clock time | customers waiting forever |

*What should happen at the limit?* The agent tells the customer that a person will help, and hands over the case. The event is logged.

??? question "Quick check: Why is a turn limit alone not enough?"

    A few turns with very large tool results can still use many tokens. Limit tokens or money too.

## Step 3: How do you handle failed calls?

!!! tip "Key idea"

    Wait and retry when an error is temporary. Do not retry when the request itself is wrong.

!!! note "Definition: Transient error"

    A transient error is a temporary failure that can succeed on a later try. Examples are timeouts and overloads.

| Error | Retry? | Example |
|---|---|---|
| rate limit (HTTP 429) | yes, after a wait | too many requests per minute |
| overloaded (HTTP 529) or timeout | yes, after a wait | high demand on the API |
| invalid request (HTTP 400) | no | a wrong parameter; fix the code |
| authentication (HTTP 401) | no | a wrong or expired key |

*Why not retry immediately?* A busy service needs time. Waiting longer after each try gives it that time.

The Claude SDKs already retry transient errors, two times by default. A second retry loop around them multiplies the requests.

??? question "Quick check: Why can retrying a changing tool be dangerous?"

    The first call may have worked before the timeout. Without an idempotent tool, the change could happen twice.

## Step 4: What happens when the process crashes?

!!! tip "Key idea"

    Save the progress after each step. After a restart, continue from the last saved step instead of starting over.

!!! note "Definition: Checkpoint"

    A checkpoint is saved progress of a task, such as the finished steps and their results. A restarted process reads it and continues.

| Without checkpoint | With checkpoint |
|---|---|
| the agent restarts the whole task | the agent continues after the last finished step |
| a change may run twice | finished changes are skipped |
| the customer repeats the request | the customer notices little |

*What else does a checkpoint enable?* Pausing a task, for example while a person approves a change, and continuing later.

??? question "Quick check: The checkpoint is saved before the address change finishes. What protects against a double change?"

    An idempotent tool with a request ID. A repeated call with the same ID changes nothing.

## Step 5: Why validate model output?

!!! tip "Key idea"

    Treat model output like user input. Check its format and values in code before the program acts on it.

| Output from the model | Check in code |
|---|---|
| `{"action": "change_address", "order_id": "43"}` | action is allowed; order ID is a number |
| `{"action": "refund"}` | unknown action; reject |
| `Sure! Here is the JSON:` | not JSON; reject or ask again |

*Does structured output make validation unnecessary?* No. Structured outputs enforce the format, but your code must still check the values and the rights.

??? question "Quick check: The model returns a valid JSON action 'change_address' for order 42, which belongs to another customer. Which check catches it?"

    A rights check in code or in the Order Service. Format validation alone cannot catch it.

## Putting it together

| Control | Support agent setting |
|---|---|
| budget | 15 turns, 200,000 tokens per session; then hand over |
| retries | SDK retries for 429, 529 and timeouts; no retry for 400 |
| checkpoints | progress saved after each step; changing tools idempotent |
| validation | every decision checked in code before it runs |

*Which values are real?* None yet. Set them from your own production data.

**You can now:**

- name the typical production problems of agents
- set a budget per task and decide what happens at the limit
- separate transient errors from errors that must not be retried
- explain how checkpoints and idempotent tools survive a crash
- validate model output before the program acts on it

## Check your understanding

??? question "1. What is a budget, and what should happen when the agent reaches it?"

    A limit on turns, tokens, money or time. The agent stops in a controlled way, hands over and logs the event.

??? question "2. Which errors should be retried?"

    Transient ones, such as rate limits, overloads and timeouts. Not invalid requests or authentication errors.

??? question "3. Spot the mistake: 'We wrap the SDK call in our own loop with 10 retries.'"

    The SDK already retries. Two retry layers multiply requests and can make an overload worse.

??? question "4. What does a checkpoint contain?"

    The finished steps of a task and their results, so a restarted process can continue.

??? question "5. Why must the program validate output even with structured outputs?"

    The format can be right while the values are wrong or not allowed. Code must check values and rights.

??? question "6. Why does an endless loop cost more and more per turn?"

    Each turn sends the whole growing history to the model again.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace retries, rate limits, checkpoints and validation in [Level 2](../02-trace/index.md).

## Sources

Checked 2026-12-12.

- [Claude API: Errors](https://platform.claude.com/docs/en/api/errors)
- [Claude API: Rate limits](https://platform.claude.com/docs/en/api/rate-limits)
- [Claude API: Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
