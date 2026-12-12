# Context Engineering: Trace

## What it is

Level 1 explained the context as a budget and named the techniques that keep it small. This level traces a long support session turn by turn. You see where the tokens go, and what clearing and compaction change in the message list. You also see how notes and retrieval keep knowledge outside, and how prompt caching makes the stable part cheaper.

!!! tip "Key idea"

    Every technique changes the message list in a precise way. Each one must keep every tool call paired with its result.

## Overview

```mermaid
flowchart TD
    G[History grows<br/>with tool results] --> C[Clear old<br/>tool results]
    C --> K[Compact at a<br/>safe cut point]
    K --> N[Notes and retrieval<br/>keep facts outside]
    N --> P[Cache the<br/>stable prefix]
    class P ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*In which order are the techniques applied?* From the lightest change to the largest, then caching for what stays.

**Your path through this lesson** (40 minutes, no installation needed)

1. Where do the tokens go in a long run? (8 min)
2. What does clearing change? (8 min)
3. Where can compaction cut the history? (8 min)
4. How do notes and retrieval work in the loop? (8 min)
5. How does prompt caching make the stable part cheaper? (8 min)

You need [Level 1](../01-understand/index.md). **Example used in this lesson:** a support session about five orders. Each `get_order_status` call returns about 500 tokens. Token numbers are estimates from the Level 4 lab, not measured model counts.

## Step 1: Where do the tokens go in a long run?

!!! tip "Key idea"

    The fixed prefix stays the same size. The history grows with every turn, mostly through tool results.

| After turn | System + tools | History | Total input of the next request |
|---|---|---|---|
| 1 | 1,500 | 600 | 2,100 |
| 5 | 1,500 | 3,000 | 4,500 |
| 20 | 1,500 | 12,000 | 13,500 |

*What makes the request grow?* The history. Over 20 turns the fixed part becomes a small share.

The total cost is the sum of all requests. A session of 20 turns resends the early tool results 19 times.

??? question "Quick check: Which number would shrink if the tool returned 100 instead of 500 tokens?"

    The history, and with it every later request. The system prompt and tools would not change.

## Step 2: What does clearing change?

!!! tip "Key idea"

    Clearing replaces the content of old tool results with a short marker. The blocks and their IDs stay, so the history remains valid.

```json title="An old tool result before and after clearing (Claude Messages API shape)"
{"type": "tool_result", "tool_use_id": "t1", "content": "order 1: shipped on 2026-12-01, carrier ..., 500 tokens"}

{"type": "tool_result", "tool_use_id": "t1", "content": "[cleared: result no longer needed]"}
```

| Kept | Removed |
|---|---|
| the tool call `t1` and its input | the raw data of result `t1` |
| the result block with ID `t1` | about 500 tokens per cleared result |
| the newest results, in full | nothing of the recent turns |

*What does the model still know after clearing?* That it called the tool, but not the old data. It can call again if needed.

The Claude API offers this as a server-side feature, *context editing*. The lab implements the same idea in a few lines.

??? question "Quick check: Why not delete the old tool result block completely?"

    The tool call would then have no result, and the API rejects the request. The marker keeps the pair valid.

## Step 3: Where can compaction cut the history?

!!! tip "Key idea"

    Cut only before a plain user message. A cut between a tool call and its result breaks the history.

Compaction replaces the old part with one summary message. The kept part must start cleanly:

| Message index | Role and content | Safe cut here? |
|---|---|---|
| 9 | assistant: tool call `t5` | no |
| 10 | user: tool result `t5` | no; its call would be cut off |
| 11 | assistant: "All five orders are checked." | no; the kept part must start with a user message |
| 12 | user: "And order 6?" | yes |

*Where is a safe cut point?* At message 12, the first plain user message near the end.

After the cut, the program sends a summary. Example summary:

> Orders 1 to 5 checked. All shipped except 3. Address of 4 changed (req-1).
 The summary is written by a model call or by code. The Claude API also offers compaction as a server-side beta feature.

!!! warning "A summary can lose facts"

    Write facts that must not get lost, such as request IDs of changes, to the notes before you compact.

??? question "Quick check: The newest message is a tool result. Can compaction keep only that message?"

    No. Its tool call would be cut off. The cut must move back to a plain user message, or compaction waits.

## Step 4: How do notes and retrieval work in the loop?

!!! tip "Key idea"

    The agent reads notes at the start and writes lasting facts during the run. It fetches large data with a tool when needed.

!!! note "Definition: Just-in-time retrieval"

    Just-in-time retrieval keeps only references, such as file paths or IDs, in the context. The agent loads the content with a tool when it needs it.

| Moment | Action | Context effect |
|---|---|---|
| session start | read `NOTES.md` into the first message | a few lasting facts |
| address changed | write "order 4: address changed, req-1" to notes | none now; safe later |
| customer asks about returns | call `search_policy("return deadline")` | one relevant paragraph, not 30 pages |
| before compaction | check that notes hold all open tasks | facts survive the summary |

*When does the agent touch notes and retrieval?* At start, after important changes, on demand, and before compaction.

??? question "Quick check: Why does the agent keep 'policy/returns.md' in context instead of the file content?"

    The path costs a few tokens. The agent loads the content only if a customer asks about returns.

## Step 5: How does prompt caching make the stable part cheaper?

!!! tip "Key idea"

    The provider can reuse a request prefix that is byte-for-byte the same as before. Put stable parts first and changing parts last.

!!! note "Definition: Prompt caching"

    Prompt caching stores the processed start of a request for a short time. A later request with the same start reads it at a lower price.

| Request order | Cache effect |
|---|---|
| tools, then system prompt, then messages | the stable start is cached; the growing history comes after it |
| current time at the start of the system prompt | the prefix changes every request; nothing is reused |

*Why does the order matter?* Caching matches the prefix exactly. One changed byte early invalidates everything after it.

Price factors for Claude, with the 5-minute cache: writing costs about 1.25 times the normal input price. Reading costs about 0.1 times; some newer models cost even less. Take a 20,000-token prefix, sent 10 times at $4 per million tokens. The lab computes $0.80 without caching and about $0.17 with caching.

??? question "Quick check: A team adds a request ID to the system prompt for logging. What happens to caching?"

    Every request has a different prefix, so the cache is never read. Put the ID after the cached part or in request metadata.

## Putting it together

```mermaid
sequenceDiagram
    participant P as Agent program
    participant N as Notes
    participant M as Model
    P->>N: read notes
    P->>M: cached prefix + notes + history
    M-->>P: tool calls and answers, many turns
    Note over P: clear old results
    P->>N: write open facts
    Note over P: compact at a plain user message
    P->>M: cached prefix + summary + recent turns
```

*What did the trace show?* Each technique has a precise effect, and all of them keep the history valid.

**You can now:**

- estimate how the history grows and what it costs over a session
- clear old tool results without breaking tool call pairs
- find a safe cut point for compaction
- plan reading and writing of notes and just-in-time retrieval
- order a request so that the stable prefix is cached

## Check your understanding

??? question "1. In a 20-turn session, why do early tool results cost more than late ones?"

    They are resent with every later request. An early result is paid for almost 20 times.

??? question "2. What must stay when you clear a tool result?"

    The result block with its tool call ID. Only its content is replaced.

??? question "3. Spot the mistake: 'We compact by keeping the last 4 messages, whatever they are.'"

    The kept part may start with a tool result whose call was cut off. Move the cut to a plain user message.

??? question "4. What should the agent write to notes before compaction?"

    Facts that must not get lost: decisions, request IDs of changes, open tasks and customer preferences.

??? question "5. Why does a timestamp at the start of the system prompt make caching useless?"

    The prefix changes in every request, so no request can reuse the cached start.

??? question "6. When is just-in-time retrieval better than putting data into the system prompt?"

    When the data is large, changes often, or is needed only in some conversations.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Build clearing, safe compaction, notes and the caching calculation in [Level 4](../04-build/index.md).

## Sources

Checked 2026-12-12. Token numbers are estimates from the lab, not measured counts.

- [Anthropic: Effective context engineering for AI agents (2025-09-29)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Claude API: Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing)
- [Claude API: Compaction](https://platform.claude.com/docs/en/build-with-claude/compaction)
- [Claude API: Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
