# The Agent Loop: Trace

## What it is

Level 1 showed the loop as an idea: send, decide, act. This level follows one real conversation message by message. You see the exact requests and responses and how the history grows. You also handle two tool calls in one answer and catch failures. At the end you can read the loop code of any framework.

!!! tip "Key idea"

    The conversation is a list that only grows. Each turn appends the model's full answer and one message with all tool results.

## Overview

```mermaid
flowchart TD
    R1[Request 1:<br/>question + tools] --> A1[Answer 1:<br/>two tool calls]
    A1 --> R2[Request 2:<br/>+ answer 1 + two results]
    R2 --> A2[Answer 2:<br/>final text]
    A1 -.->|cut off or refused| X[Stop, run nothing]
    class A2 ok
    class X fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*Which stages does the trace pass?* Two requests and two answers. A cut-off or refused answer stops the loop.

**Your path through this lesson** (40 minutes, no installation needed)

1. What exactly is in the first request? (7 min)
2. What does the first answer contain? (7 min)
3. How does the second request grow? (8 min)
4. How are two tool calls in one answer handled? (8 min)
5. Which failures must the loop catch? (10 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** a customer writes "Where are my orders 42 and 43?". The support agent has the tool `get_order_status`. The JSON follows the Claude Messages API, shortened to the relevant fields. It is not captured from a live call.

## Step 1: What exactly is in the first request?

!!! tip "Key idea"

    The first request contains the model name, an output limit, the tool definitions and one user message.

```json title="Request 1: body sent to POST /v1/messages (shortened)"
{
  "model": "claude-opus-5-5",
  "max_tokens": 16000,
  "system": "You answer questions about orders. Be brief.",
  "tools": [{
    "name": "get_order_status",
    "description": "Return the shipping status of one order.",
    "input_schema": {"type": "object",
      "properties": {"order_id": {"type": "string"}},
      "required": ["order_id"]}
  }],
  "messages": [{"role": "user", "content": "Where are my orders 42 and 43?"}]
}
```

| Field | Why it matters |
|---|---|
| `max_tokens` | upper limit for the answer; too low cuts the answer off |
| `tools[].description` | the model decides from this text when to use the tool |
| `input_schema` | the model fills inputs that match this schema |

*Which fields shape the model's decision?* The description and the schema of each tool, plus the messages.

??? question "Quick check: The description says only 'status'. What problem can this cause?"

    The model may not know when to use the tool or what it returns. A short, specific description leads to better tool choices.

## Step 2: What does the first answer contain?

!!! tip "Key idea"

    One answer can contain text and several tool calls. Each tool call has its own ID.

```json title="Answer 1: response body (shortened)"
{
  "stop_reason": "tool_use",
  "content": [
    {"type": "text", "text": "I will check both orders."},
    {"type": "tool_use", "id": "toolu_A", "name": "get_order_status",
     "input": {"order_id": "42"}},
    {"type": "tool_use", "id": "toolu_B", "name": "get_order_status",
     "input": {"order_id": "43"}}
  ],
  "usage": {"input_tokens": 410, "output_tokens": 95}
}
```

!!! note "Definition: Parallel tool calls"

    Parallel tool calls are several tool calls in one answer. The program may run them at the same time, because none depends on another.

| Block | Program action |
|---|---|
| `text` | keep it; it is part of the answer |
| `tool_use` toolu_A | run `get_order_status("42")` |
| `tool_use` toolu_B | run `get_order_status("43")` |

*What does the program do with each block?* It keeps the text and runs each tool call. The token numbers are illustrative.

??? question "Quick check: Does the program have to run toolu_A before toolu_B?"

    No. They do not depend on each other. The program can run them in any order or at the same time.

## Step 3: How does the second request grow?

!!! tip "Key idea"

    Request 2 repeats request 1 and appends the full answer 1 and one user message with both results.

The API keeps no state. So request 2 contains everything again. Only the `messages` list changes:

```json title="Request 2: the messages list (other fields as in request 1)"
[
  {"role": "user", "content": "Where are my orders 42 and 43?"},
  {"role": "assistant", "content": ["<the full content of answer 1>"]},
  {"role": "user", "content": [
    {"type": "tool_result", "tool_use_id": "toolu_A", "content": "42: shipped"},
    {"type": "tool_result", "tool_use_id": "toolu_B", "content": "43: in packing"}
  ]}
]
```

!!! note "Definition: Conversation history"

    The conversation history is the list of all messages so far. The program owns it and sends it with every request.

| Request | Messages | Input tokens (illustrative) |
|---|---|---|
| 1 | 1 | 410 |
| 2 | 3 | 560 |
| 10 turns later | 21 | several thousand |

*Why does each turn cost more?* Each request repeats the whole history. Long tool results make it grow fast.

The answer to request 2 has `stop_reason: end_turn` and the text "Order 42 is shipped. Order 43 is being packed." The loop ends.

??? question "Quick check: Why append the full answer 1 and not only its text?"

    The tool calls in answer 1 must stay in the history. Each tool result refers to a tool call by ID, and the API rejects a result without its call.

## Step 4: How are two tool calls in one answer handled?

!!! tip "Key idea"

    Answer every tool call of one answer, and put all results into one single user message.

| Program behavior | Result |
|---|---|
| both results in one user message | correct; the model continues |
| one result per message, in two messages | works, but the model learns to make fewer parallel calls |
| only the result for toolu_A | request rejected: toolu_B has no result |

*What is the right way?* One user message with one result for each tool call ID.

The order of the results in the message does not matter. The ID connects each result to its call. Running independent tools at the same time saves waiting time.

??? question "Quick check: toolu_B fails because the Order Service times out. What do you send?"

    Both results go in one message. toolu_A has the status. toolu_B has an error result with `is_error: true` and a short text, such as "Order Service timed out."

## Step 5: Which failures must the loop catch?

!!! tip "Key idea"

    Check the stop reason before you run anything, answer every tool call, and stop at your own turn limit.

The loop below is a complete manual agent loop with the Python SDK. It runs tools only for `tool_use` answers:

```python title="Python: manual agent loop with the anthropic SDK (not executed)"
messages = [{"role": "user", "content": "Where are my orders 42 and 43?"}]
for turn in range(10):  # turn limit
    response = client.messages.create(model="claude-opus-5-5", max_tokens=16000,
                                      system=SYSTEM, tools=TOOLS, messages=messages)
    messages.append({"role": "assistant", "content": response.content})
    if response.stop_reason != "tool_use":  # end_turn, max_tokens, refusal
        break
    results = [{"type": "tool_result", "tool_use_id": block.id,
                **run_tool(block.name, block.input)}  # content, maybe is_error
               for block in response.content if block.type == "tool_use"]
    messages.append({"role": "user", "content": results})
```

| Failure | What the loop does |
|---|---|
| `max_tokens` with a half tool call | stops; a production loop retries with a higher limit |
| `refusal` | stops; no tool of this turn runs |
| tool raises an exception | `run_tool` returns the error text with `is_error: true` |
| turn limit reached | loop ends; the program reports an unfinished task |

*Where does each failure end up?* Stop reasons end the loop. Tool errors go back to the model as results.

!!! warning "Validate inputs before you act"

    The model fills tool inputs. Check them in `run_tool` like any untrusted input, for example that `order_id` has only digits.

??? question "Quick check: After the loop, how do you know if the agent finished or hit the turn limit?"

    Check the last stop reason. `end_turn` means finished. A `tool_use` stop after the last turn means the limit stopped it.

## Putting it together

```mermaid
sequenceDiagram
    participant C as Customer
    participant P as Agent program
    participant M as Model
    participant O as Order Service
    C->>P: Orders 42 and 43?
    P->>M: request 1: 1 message + tools
    M-->>P: tool_use toolu_A, toolu_B
    P->>O: GET /orders/42 and /orders/43
    O-->>P: shipped, in packing
    P->>M: request 2: 3 messages, two results
    M-->>P: end_turn: final text
    P-->>C: 42 shipped, 43 in packing
```

*What did the trace show?* Two turns, a growing history, two parallel calls answered in one message.

| Rule | Reason |
|---|---|
| append the full model answer | tool results need their calls in the history |
| one result per tool call ID, in one message | the API requires every call to be answered |
| check the stop reason first | never run a cut-off or refused tool call |
| limit the turns | stop loops that make no progress |

*Which rules does every loop follow?* These four, in every framework.

**You can now:**

- read a model request and name the fields that shape the decision
- trace how the history grows and why each turn costs more tokens
- answer parallel tool calls correctly
- write or read a manual agent loop with stop-reason checks and a turn limit

## Check your understanding

??? question "1. Request 3 of a conversation contains how many messages, if each earlier turn used tools?"

    Five. There is the first user message. Each of the two earlier turns adds one assistant message and one user message with results.

??? question "2. Why do long tool results make an agent slow and expensive?"

    Each result stays in the history and is sent again with every later request. Input tokens grow with each turn.

??? question "3. Spot the mistake: a loop appends only `response.content[0].text` as the assistant message."

    The tool call blocks are lost. The next request then contains tool results without their calls, and the API rejects it.

??? question "4. A model answer has three tool calls. One tool needs a person's approval, who says no. What do you send?"

    Three results in one message. The rejected one is an error result such as "The user did not approve this action."

??? question "5. Where in the loop do you check that an order number is valid?"

    In the tool code, before the call to the Order Service. Model output is untrusted input.

??? question "6. How does a framework like LangChain relate to this loop?"

    It runs the same loop for you. It builds the tool definitions, appends answers and results, and stops at a limit.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next in the [curriculum plan](../../../coverage-plan.md): tool design and MCP.
- Compare frameworks that run this loop in [AI agent frameworks, Decide](../../../agent-frameworks/levels/03-decide/index.md).

## Sources

Checked 2026-12-12. The JSON and code follow the Claude Messages API; they are shortened, not captured from a live call, and the token numbers are illustrative.

- [Claude API: Tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- [Claude API: How to implement tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use)
- [Claude API: Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
