# Context Engineering: Understand

## What it is

A language model knows only what is in the current request. This text is its context: instructions, tool definitions, the conversation so far and tool results. The space for it is limited, and every token costs money and time. Context engineering decides what goes into this space and what stays outside. It matters most for agents, because each turn adds more text.

!!! tip "Key idea"

    The model can use only what is in its context. Fill it with the few tokens that matter for the next step.

## Overview

Context engineering asks three questions for every piece of information.

```mermaid
flowchart TD
    I[Piece of information] --> N{Needed for<br/>the next step?}
    N -->|yes| K[Keep it<br/>in the context]
    N -->|later| O[Move it out:<br/>summary, file, lookup]
    N -->|no| D[Drop it]
    class K ok
    class D fail
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
    classDef fail fill:#fff0ee,stroke:#b42318,color:#172b46
```

*What happens to each piece of information?* Keep it, move it out for later, or drop it.

**Your path through this lesson** (30 minutes, no installation needed)

1. What is the context? (6 min)
2. Why is the context a budget? (6 min)
3. What belongs in the instructions and tools? (6 min)
4. How do long runs stay within the window? (6 min)
5. Where does knowledge live outside the context? (6 min)

You need [The Agent Loop, Level 2](../../../agent-loop/levels/02-trace/index.md).

**Example used in this lesson:** the support agent of the fictional online shop. A customer chats for an hour about several orders. The agent calls the *Order Service* many times.

## Step 1: What is the context?

!!! tip "Key idea"

    The context is everything sent in one request. Text that is not sent does not exist for the model.

!!! note "Definition: Token"

    A token is the unit in which models read and bill text. In English, one token is roughly four characters.

!!! note "Definition: Context window"

    The context window is the maximum number of tokens one request can contain, input and output together.

| Part of the context | Support agent example | Changes per turn? |
|---|---|---|
| system prompt | role, rules, tone | no |
| tool definitions | `get_order_status`, `change_delivery_address` | no |
| conversation history | customer messages, model answers | grows |
| tool results | order data from the Order Service | grows, often fast |

*Which parts grow?* The history and the tool results. The fixed parts stay the same in every request.

??? question "Quick check: The agent read an order's details 20 turns ago. Does the model still know them?"

    Only if that tool result is still in the history sent with this request. If it was removed, the model does not know it.

## Step 2: Why is the context a budget?

!!! tip "Key idea"

    More context costs more money and time, and it can make the model miss the important part.

Even with a very large context window, a full context has costs:

| Effect of a large context | Why it matters |
|---|---|
| cost | input tokens are billed in every request |
| latency | the model reads all of it before it answers |
| focus | the key fact can drown among many unimportant ones |
| hard limit | at the window size, requests fail |

*Why not send everything?* Each extra token costs on every turn and can distract the model.

Anthropic's guidance sums it up: aim for the smallest set of high-signal tokens.

??? question "Quick check: A tool returns 5,000 tokens of order history, but the agent needs one date. What is the problem?"

    The 5,000 tokens stay in the history and are paid for again on every later turn. The tool should return only what is needed.

## Step 3: What belongs in the instructions and tools?

!!! tip "Key idea"

    Give clear principles and a few good examples, not long lists of rules for every case.

The system prompt and the tool definitions are sent with every request. Keep them clear and short.

| Instruction style | Effect |
|---|---|
| 40 rules like "if the customer says X, answer Y" | brittle; unknown cases break it |
| vague: "be helpful" | the model guesses the rules |
| clear role, goals, limits, two or three examples | the model can handle new cases |

*Which style works?* Clear principles with a few examples. Overlapping tools also confuse the model.

??? question "Quick check: Why do overlapping tools hurt the context?"

    Each definition costs tokens in every request, and the model must guess which of two similar tools to use.

## Step 4: How do long runs stay within the window?

!!! tip "Key idea"

    Remove what is no longer needed and summarize what is old. Keep recent turns complete.

!!! note "Definition: Compaction"

    Compaction replaces the older part of a conversation with a short summary. The recent turns stay as they are.

| Technique | What it does | What is lost |
|---|---|---|
| clear old tool results | keeps the call, replaces the old result with a short marker | the old raw data |
| compaction | summarizes old turns into one message | details the summary leaves out |
| subagent | does a subtask in its own context, returns a short result | the subagent's working steps |

*Which technique for which problem?* Clear first, because it is the lightest. Compact when the history is still too long.

??? question "Quick check: Why clear old tool results before you compact?"

    Clearing is simple and keeps the conversation structure. Compaction rewrites the history and can lose details.

## Step 5: Where does knowledge live outside the context?

!!! tip "Key idea"

    Write lasting facts to notes, and fetch large data only when it is needed.

!!! note "Definition: Notes as memory"

    Notes as memory means the agent writes important facts to a file or store. It reads them back later, even after compaction or in a new session.

!!! note "Definition: Retrieval"

    Retrieval fetches relevant data into the context only when needed, for example by a search tool. RAG (retrieval-augmented generation) is the common name for this.

| Information | Where it lives |
|---|---|
| "customer prefers email" | notes file, read at the start |
| the full return policy (30 pages) | document store; the agent searches it when asked |
| order 42's current status | Order Service; fetched by tool each time |

*Where does each piece live?* Lasting facts in notes, large documents behind search, live data behind tools.

??? question "Quick check: Why not put the whole return policy into the system prompt?"

    It costs tokens in every request, even when nobody asks about returns. A search tool loads only the relevant part.

## Putting it together

```mermaid
sequenceDiagram
    participant P as Agent program
    participant M as Model
    participant N as Notes file
    P->>N: read notes at start
    P->>M: system + tools + notes + recent turns
    M-->>P: tool call, then answer
    Note over P: history near budget: clear old results, then compact
    P->>N: write lasting fact
    P->>M: system + tools + summary + recent turns
```

*How does the agent keep its context useful?* It loads notes, keeps recent turns, clears and compacts old ones, and writes lasting facts down.

**You can now:**

- name the parts of the context and which ones grow
- explain why a large context costs money, time and focus
- write instructions as clear principles with a few examples
- choose between clearing, compaction and subagents
- decide what belongs in notes, behind search or behind a tool

## Check your understanding

??? question "1. What is the difference between the context and the context window?"

    The context is what one request contains. The context window is the maximum size of a request.

??? question "2. Why do tool results grow the context faster than customer messages?"

    Tools often return long data, and each result stays in the history for all later turns.

??? question "3. Spot the mistake: 'Our model has a huge context window, so we keep every tool result forever.'"

    Each result is paid for on every turn and slows the model. It can also hide the important facts. Clear or compact old results.

??? question "4. What is lost in compaction, and how do you protect important facts?"

    Details that the summary leaves out. Write important facts to notes before compaction, or keep them in the summary.

??? question "5. Where should the agent keep 'the customer wants delivery after 6 pm'?"

    In its notes, so the fact survives compaction and is available in the next session.

??? question "6. What is retrieval, and when is it better than preloading?"

    Retrieval fetches data only when needed, for example with a search tool. It is better when the data is large or changes often.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace token growth, clearing, compaction and prompt caching in [Level 2](../02-trace/index.md).

## Sources

Checked 2026-12-12.

- [Anthropic: Effective context engineering for AI agents (2025-09-29)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Claude API: Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)
- [Anthropic: Writing effective tools for agents (2025-09-11)](https://www.anthropic.com/engineering/writing-tools-for-agents)
