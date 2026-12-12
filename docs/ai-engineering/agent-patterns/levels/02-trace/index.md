# Agent Patterns: Trace

## What it is

Level 1 named the patterns. This level traces how each one runs in the shop's support system, call by call. You see who decides each step and how many model calls happen. You also see what each pattern costs. The traces use small Python sketches in which `llm(prompt)` stands for one model call.

!!! tip "Key idea"

    Count the model calls and find who decides the next step. These two facts explain the cost and the risk of each pattern.

## Overview

```mermaid
flowchart TD
    C[Chain and routing:<br/>code decides] --> P[Parallel and evaluator:<br/>code loops and combines]
    P --> O[Orchestrator:<br/>model plans, code runs]
    O --> M[Lead agent and subagents:<br/>models decide]
```

*How does control move?* From code to the model, step by step. The number of calls grows with it.

**Your path through this lesson** (40 minutes, no installation needed)

1. How do chaining and routing run? (8 min)
2. How do parallelization and evaluator–optimizer run? (8 min)
3. How does orchestrator–workers run? (8 min)
4. How do a lead agent and subagents work together? (8 min)
5. What does each pattern cost? (8 min)

You need [Level 1](../01-understand/index.md) and [Context Engineering, Level 1](../../../context-engineering/levels/01-understand/index.md).

**Example used in this lesson:** the email `"Where is order 42? Also, my bill shows the wrong address."`

## Step 1: How do chaining and routing run?

!!! tip "Key idea"

    In both patterns, your code runs fixed steps. A check between steps can stop a bad result early.

!!! note "Definition: Gate"

    A gate is a code check between two steps. If the check fails, the workflow stops or takes another path.

```python title="Sketch: routing, then a two-step chain"
category = llm(f"Classify as delivery, billing or returns: {email}")
draft = llm(PROMPTS[category] + email)            # step 1: specialized prompt
if len(draft) > 1200 or "order" not in draft:     # gate: plain code check
    draft = llm(f"Shorten and mention the order: {draft}")
reply = llm(f"Check tone and fix if needed: {draft}")  # step 2
```

| Call | Decided by | Purpose |
|---|---|---|
| classify | code calls it always | choose the route |
| draft | code, with the route's prompt | specialized answer |
| fix (only if the gate fails) | code | repair a known problem |
| tone check | code calls it always | quality |

*How many calls?* Three, or four if the gate fails. The path is fully predictable.

Our email has two topics. A single route would miss the bill. A router can return several categories, or the email goes to the agent.

??? question "Quick check: Why put a plain code check between steps instead of another model call?"

    Code checks are free, fast and always give the same result. Use the model only where judgment is needed.

## Step 2: How do parallelization and evaluator–optimizer run?

!!! tip "Key idea"

    Parallel calls save time when parts are independent. An evaluator loop improves quality, but it needs clear criteria and a turn limit.

```python title="Sketch: parallel checks, then an evaluator loop"
policy, tone = run_parallel(llm(f"Does this break policy? {draft}"),
                            llm(f"Is this polite? {draft}"))
for attempt in range(3):                         # hard limit
    verdict = llm(f"Rate against the checklist, PASS or list problems: {draft}")
    if verdict.startswith("PASS"):
        break
    draft = llm(f"Fix these problems: {verdict}\n{draft}")
```

| Pattern | Calls | Time |
|---|---|---|
| sectioning (policy + tone) | 2 | time of the slower call |
| voting (same check 3 times) | 3 | time of the slowest call |
| evaluator–optimizer | 1 to 6 (limit 3 rounds) | grows with each round |

*Why the limit?* An evaluator may never be satisfied. The loop must end.

??? question "Quick check: The evaluator says 'make it better' without details. What is wrong?"

    It has no clear criteria. Give it a checklist so that its feedback says exactly what to fix.

## Step 3: How does orchestrator–workers run?

!!! tip "Key idea"

    The orchestrator model decides which subtasks exist. Code runs them and gives the results back for a final answer.

```mermaid
sequenceDiagram
    participant C as Code
    participant O as Orchestrator model
    participant W as Worker model
    C->>O: email + list of available checks
    O-->>C: plan: shipment check, billing check
    C->>W: shipment check for order 42
    C->>W: billing check for order 42
    W-->>C: two short results
    C->>O: results
    O-->>C: final reply
```

*Who knows the subtasks?* Only the orchestrator, after reading the email. Another email gets another plan.

This fits our two-topic email: the orchestrator plans one subtask per topic. Code still controls the limits, such as the maximum number of subtasks.

??? question "Quick check: How does orchestrator–workers differ from parallelization?"

    In parallelization, code fixes the subtasks in advance. In orchestrator–workers, the model chooses them per input.

## Step 4: How do a lead agent and subagents work together?

!!! tip "Key idea"

    Each subagent needs a clear objective, an output format, tool guidance and task boundaries. Otherwise subagents repeat each other's work.

| Part of the brief | Example for a carrier comparison |
|---|---|
| objective | find the return terms of carriers 1 to 10 |
| output format | a table: carrier, return days, fee, source link |
| tools and sources | web search; only official carrier pages |
| boundaries | do not research prices; stop after 15 tool calls |

*What happens with a vague brief?* Anthropic observed that subagents duplicated work and misread the task.

Effort should match the task. Anthropic's guidance: a simple fact needs one agent with 3 to 10 tool calls. A direct comparison needs 2 to 4 subagents. Complex research can use more than 10.

!!! warning "Too many subagents"

    An early failure mode was 50 subagents for a simple question. Put effort rules into the lead agent's prompt.

??? question "Quick check: Why does the lead agent save its plan to memory?"

    Its context can fill up during a long run. A saved plan survives compaction.

## Step 5: What does each pattern cost?

!!! tip "Key idea"

    Workflow costs are known before the run. Agent and multi-agent costs vary, so set limits.

| Pattern | Model calls for our email | Predictable? |
|---|---|---|
| chain with routing | 3 to 4 | yes |
| evaluator–optimizer | up to 7 with the draft | bounded by the limit |
| one agent with tools | about 3 to 8 | no; set a turn limit |
| lead agent with subagents | dozens, with own contexts | no; about 15 times the tokens of chat |

*Which one would you pick for this email?* One agent with order tools. A multi-agent system would cost much more for no benefit.

??? question "Quick check: How do you keep an agent's cost bounded?"

    Set a maximum number of turns and tool calls, and a token or money budget per task.

## Putting it together

| Pattern | Who decides | Typical calls |
|---|---|---|
| chaining, routing | code | fixed and few |
| parallel, evaluator | code with loops | fixed or bounded |
| orchestrator–workers | model plans, code runs | varies per input |
| agent, multi-agent | models | varies; needs limits |

*What did the traces show?* The more the model decides, the more calls happen and the more limits you need.

**You can now:**

- trace routing and chaining with a gate
- run parallel checks and a bounded evaluator loop
- explain how an orchestrator plans subtasks per input
- write a subagent brief with objective, format, tools and boundaries
- compare the call count and predictability of each pattern

## Check your understanding

??? question "1. What is a gate, and why is it often plain code?"

    A check between two steps. Plain code is free, fast and gives the same result every time.

??? question "2. Why must an evaluator–optimizer loop have a limit?"

    The evaluator may never pass the result. Without a limit, the loop runs and costs forever.

??? question "3. What does the orchestrator decide that code decides in parallelization?"

    Which subtasks exist for this input.

??? question "4. Spot the mistake: 'Subagent brief: research carriers.'"

    No output format, no tool guidance, no boundaries. Subagents will overlap or research the wrong things.

??? question "5. A two-topic email reaches a router with one route per email. What goes wrong?"

    One topic gets lost. The router must allow several routes, or the email goes to an agent.

??? question "6. Which pattern has the most predictable cost, and why?"

    Prompt chaining. Code fixes the number of calls before the run.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: choose and record a pattern for a real task in [Level 3](../03-decide/index.md).

## Sources

Checked 2026-12-12. Call counts for the example are estimates.

- [Anthropic: Building effective agents (2024-12-19)](https://www.anthropic.com/engineering/building-effective-agents)
- [Anthropic: How we built our multi-agent research system (2025-06-13)](https://www.anthropic.com/engineering/multi-agent-research-system)
