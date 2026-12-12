# Agent Operations: Operate

## What it is

A reliable runner is not enough on its own. The agent also needs a place to run and enough API capacity. It needs cost control and a safe way to change models and prompts. This level covers these tasks. It compares self-hosted agents with managed agent services. It then shows how to plan capacity and keep costs in check. Finally, it shows how to roll out changes and handle outages of the model provider.

!!! tip "Key idea"

    Decide who runs the loop and the tools, then manage capacity, cost and changes like for any production service.

## Overview

```mermaid
flowchart TD
    H[1. Hosting:<br/>self-hosted or managed] --> C[2. Capacity:<br/>rate limits and queues]
    C --> K[3. Cost:<br/>budgets and caching]
    K --> R[4. Changes:<br/>staged rollouts]
    R --> O[5. Outages:<br/>fallbacks and handover]
```

*Which decision comes first?* Hosting. It decides which of the other tasks are yours.

**Your path through this lesson** (40 minutes)

1. Self-hosted or managed: who runs the agent? (10 min)
2. How do you plan capacity? (7 min)
3. How do you keep cost under control? (8 min)
4. How do you roll out a new model or prompt? (8 min)
5. What happens when the model provider fails? (7 min)

You need [Level 4](../04-build/index.md).

**Example used in this lesson:** the support agent with about 2,000 sessions per day and peaks during sales events.

## Step 1: Self-hosted or managed: who runs the agent?

!!! tip "Key idea"

    Self-hosting gives full control and full work. A managed service runs the loop and the sandbox for you, with less control.

!!! note "Definition: Managed agent service"

    A managed agent service runs the agent loop and a workspace for its tools on the provider's infrastructure. You configure the agent and start sessions.

| Question | Self-hosted loop | Managed service (example: Claude Managed Agents) |
|---|---|---|
| who runs the loop | your code: Messages API, Agent SDK or LangGraph | the provider |
| where tools run | your servers or containers | a container per session; or your own sandbox |
| your work | scaling, state, sandboxing, updates | agent configuration, tools, monitoring |
| billing | tokens plus your servers | tokens plus session runtime |

*When does self-hosting fit?* When data must stay in your systems, or you need full control of the loop.

Claude Managed Agents is in beta (December 2026). Check data retention and compliance rules before you choose any managed service.

??? question "Quick check: The support agent's tools must call the Order Service inside the company network. Which options remain?"

    A self-hosted loop, or a managed service with a self-hosted sandbox that runs tools in your network.

## Step 2: How do you plan capacity?

!!! tip "Key idea"

    Estimate tokens per minute at the peak, compare them with your rate limits, and queue the rest.

| Value | Support agent estimate |
|---|---|
| sessions per minute at peak | 50 |
| model calls per session | 6 |
| input tokens per call (average) | 8,000 |
| input tokens per minute at peak | 50 × 6 × 8,000 = 2,400,000 |

*What if the limit is lower?* Queue sessions, cache stable prefixes, reduce context, or ask the provider for a higher limit.

The numbers are a fictional example. Measure your own values from traces.

??? question "Quick check: How does prompt caching help with rate limits?"

    It always reduces the cost of repeated prefixes. Check your provider's rules on whether cached tokens count toward the limit.

## Step 3: How do you keep cost under control?

!!! tip "Key idea"

    Measure cost per completed task, not per request. Then use the cheapest controls first.

| Control | Effect |
|---|---|
| prompt caching | stable prefixes cost a fraction on repeated calls |
| smaller context | clear old tool results; return short tool results |
| budgets per task and customer | stop loops and cost attacks |
| right model and effort per route | simple routes use a cheaper setting |

*Why per completed task?* A cheaper request that needs more turns or retries is not cheaper in the end.

??? question "Quick check: A cheaper model halves the price per call but needs twice as many turns. What happens to the cost?"

    It stays about the same or rises, because the history grows with each extra turn. Measure per task.

## Step 4: How do you roll out a new model or prompt?

!!! tip "Key idea"

    Change one thing at a time, pass the evals, then send a small share of traffic first.

| Stage | Check |
|---|---|
| offline | regression evals pass; cost and turn counts compared |
| canary | 5% of sessions; compare metrics by version |
| full rollout | after a day without problems |
| rollback | one switch back to the old version |

*Why record the version in every trace?* To compare the canary with the old version directly.

!!! warning "Model updates are changes"

    A new model version changes behavior, even with the same prompt. Treat it like a code release.

??? question "Quick check: The canary shows 30% more turns per session but the same quality. Do you roll out?"

    Not yet. Find out why turns rose; cost and latency would rise for everyone.

## Step 5: What happens when the model provider fails?

!!! tip "Key idea"

    Plan for a provider outage: a fallback where possible, and a clean handover to people.

| Situation | Response |
|---|---|
| short overload | SDK retries; the queue absorbs the peak |
| longer outage | fallback model or region, if tested in the evals |
| no fallback available | the agent says so and hands over to people |
| afterwards | review the incident; check queue size and budgets |

*Why must the fallback be tested?* Another model behaves differently. Without evals, the fallback can cause wrong actions.

??? question "Quick check: Why keep a human support channel even with a good agent?"

    Outages, budget stops and hard cases need people. The handover must always work.

## Putting it together

| Area | Support agent decision |
|---|---|
| hosting | self-hosted loop near the Order Service; managed service evaluated |
| capacity | peak estimate from traces; queue for bursts |
| cost | caching, short tool results, budgets, cost per task |
| changes | evals, 5% canary, rollback switch |
| outages | retries, tested fallback, handover to people |

*What makes the agent operable?* Clear ownership, measured capacity and cost, and safe ways to change and fail.

**You can now:**

- choose between a self-hosted loop and a managed agent service
- estimate peak capacity and plan queues
- control cost per completed task
- roll out models and prompts in stages
- plan for provider outages

## Check your understanding

??? question "1. What does a managed agent service take over, and what stays your work?"

    It runs the loop and the tool workspace. Agent configuration, tools, data rules and monitoring stay yours.

??? question "2. Diagnose: 429 errors appear only during sales events. What do you do?"

    Estimate peak tokens per minute, queue sessions, reduce and cache context, and raise limits if needed.

??? question "3. Spot the mistake: 'We switched to the new model version directly; the prompt did not change.'"

    The model change alone changes behavior. Run evals and a canary first.

??? question "4. Why measure cost per completed task?"

    Cheaper requests that need more turns or retries can cost more in total.

??? question "5. Why must a fallback model pass the evals before an outage?"

    It behaves differently. Untested, it can take wrong actions exactly when the team is under pressure.

??? question "6. Diagnose: cost per session doubled after a canary of a new prompt. Which metrics do you compare?"

    Turns, input tokens and cache reads per session, split by version.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next in the [curriculum plan](../../../coverage-plan.md): framework labs for LangGraph and the Claude Agent SDK.

## Sources

Checked 2026-12-12. Capacity numbers are a fictional example.

- [Claude Managed Agents: Overview](https://platform.claude.com/docs/en/managed-agents/overview)
- [Claude API: Rate limits](https://platform.claude.com/docs/en/api/rate-limits)
- [Claude API: Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
