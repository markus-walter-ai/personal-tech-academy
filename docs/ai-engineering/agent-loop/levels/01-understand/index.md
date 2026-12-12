# The Agent Loop: Understand

## What it is

The agent loop is how an agent program and a language model work together. The program sends the conversation and a list of tools to the model. The model answers with text, or it asks for a tool. The program runs the tool and sends the result back. This repeats until the model gives a final answer. Every agent framework hides this loop, but it is always there.

!!! tip "Key idea"

    One turn is one model call. The loop repeats turns until the model stops asking for tools.

## Overview

Each turn has the same three parts: send, decide, act.

```mermaid
flowchart TD
    S[Program sends<br/>messages + tools] --> D{Model decides}
    D -->|asks for a tool| R[Program runs tool,<br/>adds result]
    R --> S
    D -->|final text| E[Loop ends]
    class S,R service
    class D authority
    class E ok
    classDef service fill:#eaf2ff,stroke:#2864b7,color:#172b46
    classDef authority fill:#f3ecff,stroke:#6941c6,color:#172b46
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*What happens in each turn?* The program sends everything so far. The model asks for a tool or ends the loop.

**Your path through this lesson** (30 minutes, no installation needed)

1. What does the program send to the model? (6 min)
2. How does the model ask for a tool? (6 min)
3. How does the result get back? (6 min)
4. When does the loop end? (6 min)
5. What happens when a tool fails? (6 min)

You need [AI agent frameworks, Level 1](../../../agent-frameworks/levels/01-understand/index.md).

**Example used in this lesson:** the support agent of the fictional online shop. A customer asks "Where is order 42?". The agent has one tool, `get_order_status`, which calls the *Order Service*. Field names follow the Claude Messages API.

## Step 1: What does the program send to the model?

!!! tip "Key idea"

    Each call contains the whole conversation so far plus the description of every tool. The model remembers nothing between calls.

The model API does not store the conversation. So the program sends everything again on each call.

!!! note "Definition: Message"

    A message is one entry in the conversation with a role. The role `user` is the program or the customer; the role `assistant` is the model.

!!! note "Definition: Tool definition"

    A tool definition gives a tool's name and what it does. A JSON schema describes its inputs.

| Part of the request | Example in the support agent |
|---|---|
| system prompt | "You answer questions about orders. Be brief." |
| tool definitions | `get_order_status` with input `order_id` (string) |
| messages | user: "Where is order 42?" |

*What does the model see?* Only what is in this request. Anything not sent does not exist for the model.

??? question "Quick check: The program forgets to send an earlier tool result. What does the model know about it?"

    Nothing. The model only reads the current request. A result that is not sent again is lost for this call.

## Step 2: How does the model ask for a tool?

!!! tip "Key idea"

    The model answers with a tool call: a name, inputs and an ID. The stop reason tells the program that a tool is wanted.

The model cannot reach the Order Service. Instead it returns a structured request.

!!! note "Definition: Tool call"

    A tool call is a block in the model's answer that names a tool and its inputs. It has an ID so that the result can refer to it.

!!! note "Definition: Stop reason"

    The stop reason says why the model stopped writing. **Example:** `tool_use` means "run the tools I asked for"; `end_turn` means "I am done".

```json title="Model response: a tool call (Claude Messages API, shortened)"
{
  "stop_reason": "tool_use",
  "content": [
    {"type": "text", "text": "I will check the order."},
    {"type": "tool_use", "id": "toolu_01", "name": "get_order_status",
     "input": {"order_id": "42"}}
  ]
}
```

| Field | Meaning |
|---|---|
| `stop_reason: tool_use` | the model waits for tool results |
| `id: toolu_01` | the result must name this ID |
| `name`, `input` | which tool to run, with which values |

*What must the program read?* The stop reason first, then each tool call with its ID.

??? question "Quick check: Who chooses the value of order_id in the tool call?"

    The model. It reads "order 42" in the customer's message and fills the input. The program should still check the value before it uses it.

## Step 3: How does the result get back?

!!! tip "Key idea"

    The program adds the model's answer and a tool result with the same ID. Then it calls the model again.

!!! note "Definition: Tool result"

    A tool result is a block in the next `user` message. It carries the ID of the tool call and the output of the tool.

```mermaid
sequenceDiagram
    participant P as Agent program
    participant M as Model
    participant O as Order Service
    P->>M: call 1: question + tools
    M-->>P: tool call toolu_01: get_order_status("42")
    P->>O: GET /orders/42
    O-->>P: status: shipped
    P->>M: call 2: question + tool call + result toolu_01
    M-->>P: "Order 42 was shipped." (end_turn)
```

*Why two model calls?* The first call asks for data. The second call contains the data and produces the answer.

??? question "Quick check: Why must the tool result carry the ID toolu_01?"

    The model can ask for several tools at once. The ID tells it which result belongs to which call.

## Step 4: When does the loop end?

!!! tip "Key idea"

    The loop ends when the model stops asking for tools, or when the program's own limit is reached.

!!! note "Definition: Turn"

    A turn is one model call with the program's reaction to it. **Example:** the support agent above needs two turns.

!!! note "Definition: Turn limit"

    A turn limit is the maximum number of turns the program allows. It stops an agent that keeps calling tools without progress.

| Stop reason | Program action |
|---|---|
| `tool_use` | run the tools, send the results, start the next turn |
| `end_turn` | show the answer and stop |
| `max_tokens` | answer cut off: do not run a cut-off tool call; retry with a higher limit |
| `refusal` | the model declined: stop and do not run tools from this turn |

*What does the program do for each stop reason?* Only `tool_use` continues the loop.

??? question "Quick check: An agent has run 50 turns and still asks for tools. What protects you?"

    The turn limit. The program stops the loop and reports that the task was not finished.

## Step 5: What happens when a tool fails?

!!! tip "Key idea"

    Send the error to the model as a tool result. The model can then try another way or tell the customer.

Suppose the Order Service does not know order 4200. The program must not just crash or stop. It sends the error back, marked as an error.

```json title="Next user message: a tool result that reports an error (Claude Messages API)"
{"role": "user", "content": [
  {"type": "tool_result", "tool_use_id": "toolu_02",
   "content": "Order 4200 not found. Valid order numbers have 1 to 3 digits.",
   "is_error": true}
]}
```

| Tool result | What the model can do |
|---|---|
| "Error 500" | guess, or give up |
| "Order 4200 not found. Valid numbers have 1 to 3 digits." | ask the customer for the right number |

*Why does the error text matter?* A specific error lets the model choose a sensible next step.

!!! warning "Every tool call needs an answer"

    Each tool call needs a result with its ID in the next message. This is true even if the tool failed. Otherwise the API rejects the request.

??? question "Quick check: The Order Service does not answer within 5 seconds. What does the program send to the model?"

    A tool result with `is_error: true` and a short text, for example "Order Service timed out, try again later."

## Putting it together

```mermaid
sequenceDiagram
    participant C as Customer
    participant P as Agent program
    participant M as Model
    participant O as Order Service
    C->>P: Where is order 42?
    P->>M: turn 1: messages + tools
    M-->>P: tool_use: get_order_status("42")
    P->>O: GET /orders/42
    O-->>P: shipped
    P->>M: turn 2: messages + tool result
    M-->>P: end_turn: "Order 42 was shipped."
    P-->>C: Order 42 was shipped.
```

*What is the whole loop?* Send everything, read the stop reason, run tools, send results, repeat until `end_turn`.

**You can now:**

- name the parts of a model request: system prompt, tool definitions, messages
- explain a tool call, its ID and the stop reason `tool_use`
- explain why the program sends the full history on every call
- say what the program does for each stop reason
- return a tool error so that the model can react

## Check your understanding

??? question "1. Why does the program send the whole conversation on every call?"

    The model API does not keep the conversation. The model only knows what is in the current request.

??? question "2. What tells the program that it must run a tool?"

    The stop reason `tool_use` and one or more tool call blocks in the model's answer.

??? question "3. How does the model know which result belongs to which tool call?"

    Each tool result carries the ID of its tool call, for example `toolu_01`.

??? question "4. Spot the mistake: 'When a tool fails, our program skips the result and calls the model again.'"

    Every tool call needs a result. Send the error as a tool result marked as an error, so the model can react.

??? question "5. The answer has stop reason max_tokens and contains half a tool call. What do you do?"

    Do not run the tool. The input may be incomplete. Retry with a higher output limit.

??? question "6. Why does an agent need a turn limit even if the model is good?"

    A tool can keep failing or return useless data. Without a limit the loop can run on and cost money without progress.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace the real messages, the growing history, parallel calls and errors in [Level 2](../02-trace/index.md).
- The [curriculum plan](../../../coverage-plan.md) shows the next topics.

## Sources

Checked 2026-12-12. The JSON fragments follow the Claude Messages API and are shortened; they are not captured from a live call.

- [Claude API: Tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- [Claude API: Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
- [Anthropic: Building effective agents (2024-12-19)](https://www.anthropic.com/engineering/building-effective-agents)
