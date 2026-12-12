# Agent Evaluation: Operate

## What it is

Evals before release show how the agent handles known tasks. Production shows how it handles real customers, with requests that no eval set contains. Operating an agent therefore needs tracing. A trace records every model call and tool call with tokens, cost, time and errors. Metrics and alerts come from these traces. Real failures go back into the eval set, so the next release is tested against them.

!!! tip "Key idea"

    Trace every session, watch a few key metrics, and turn production failures into eval tasks.

## Overview

```mermaid
flowchart TD
    T[1. Trace sessions:<br/>spans with attributes] --> M[2. Metrics:<br/>tokens, cost, latency, errors]
    M --> Q[3. Quality signals:<br/>sampled grading, feedback]
    Q --> E[4. New eval tasks<br/>from real failures]
    E --> T
```

*Why a cycle?* Production finds cases that the evals missed; the evals then protect against them.

**Your path through this lesson** (40 minutes)

1. What does a trace of an agent session contain? (8 min)
2. Which metrics should you watch? (8 min)
3. How do you measure quality in production? (8 min)
4. How do you diagnose a metric change? (8 min)
5. How do production cases improve the evals? (8 min)

You need [Level 4](../04-build/index.md).

**Example used in this lesson:** the support agent in production with about 2,000 sessions per day.

## Step 1: What does a trace of an agent session contain?

!!! tip "Key idea"

    A trace is a tree of spans. One span covers the agent run; the others cover each model call and tool call.

!!! note "Definition: Span"

    A span is one timed operation in a trace, such as a model call or a tool call. It carries attributes such as the model name or token counts.

| Span (OpenTelemetry GenAI names) | Example attributes |
|---|---|
| `invoke_agent` | `gen_ai.agent.name`, total duration |
| model call | `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` |
| `execute_tool` | `gen_ai.tool.name`, `gen_ai.tool.call.id`, error status |

*Why use standard names?* Tracing tools can then show agent traces without custom code.

The OpenTelemetry GenAI conventions have the status *Development* and moved to their own repository. Names can still change; check the version that your library uses.

??? question "Quick check: Which span would show that the Order Service was slow?"

    The `execute_tool` span of the Order Service tool call. Its duration shows the wait.

## Step 2: Which metrics should you watch?

!!! tip "Key idea"

    Watch cost, latency, errors and loop length per task. Alert on changes, not on single values.

| Metric | Why it matters | Example alert |
|---|---|---|
| tokens and cost per session | budget; cost attacks; context growth | daily cost 50% above the 7-day average |
| latency (p95) per session | customers wait | p95 above 30 seconds for 15 minutes |
| tool error rate per tool | broken backends or bad arguments | errors of one tool above 5% |
| turns per session | loops and confusion | sessions with 15 turns double |

*Why p95 and not the average?* The average hides the slow sessions that customers complain about.

The alert values are a fictional starting point. Set real ones from a few weeks of your own data.

??? question "Quick check: Cost per session rises, but the number of sessions is the same. What could cause it?"

    Longer contexts, more turns, or a loop. Compare the token and turn metrics in the traces.

## Step 3: How do you measure quality in production?

!!! tip "Key idea"

    Production has no answer key. Combine outcome signals, sampled grading and user feedback.

| Signal | Example |
|---|---|
| outcome signals | the customer contacts support again within 24 hours |
| sampled grading | a model grader rates 2% of sessions against the rubric |
| user feedback | thumbs down, complaints, escalations to a person |
| human review | a person reads 20 flagged transcripts per week |

*Why sample instead of grading every session?* Grading costs money. A random sample shows the trend at a small cost.

!!! warning "Traces hold personal data"

    Transcripts contain customer data. Restrict access, set a retention period and remove personal data before you add a case to an eval set.

??? question "Quick check: Why is 'customer contacts support again' a useful quality signal?"

    It suggests that the first answer did not solve the problem, and it needs no grader.

## Step 4: How do you diagnose a metric change?

!!! tip "Key idea"

    Start from the metric, find example traces, and compare them with traces from before the change.

| Symptom | First traces to open | Common cause |
|---|---|---|
| tool error rate of `change_delivery_address` jumps | failed `execute_tool` spans | backend change or new argument format |
| p95 latency doubles | slowest `invoke_agent` spans | one slow tool or many more turns |
| cost per session rises after a release | sessions with most input tokens | larger tool results or lost caching |
| more escalations, metrics normal | flagged transcripts | quality problem; needs reading |

*What should you check right after a release?* Compare the metrics of the new version with the old one, split by version.

??? question "Quick check: Why record the agent version as a trace attribute?"

    So that you can compare metrics and traces of two versions directly.

## Step 5: How do production cases improve the evals?

!!! tip "Key idea"

    Every important production failure becomes an eval task. The eval set then grows with real cases.

| From production | To the eval set |
|---|---|
| flagged transcript: address change not done | task with an outcome check on the address |
| new request type: split delivery | capability task; starts at a low pass rate |
| fixed bug | regression task that must pass |

*What must you remove before saving a case?* Personal data. Replace names and addresses with test data.

??? question "Quick check: A capability task from production now passes in 8 of 8 trials for a month. What do you do?"

    Move it to the regression set, so that future changes cannot break it unnoticed.

## Putting it together

| Phase | Support agent practice |
|---|---|
| trace | spans for the agent run, model calls and tool calls |
| watch | cost, p95 latency, tool errors and turns, split by version |
| measure quality | outcome signals, sampled grading, feedback, human review |
| improve | turn failures into anonymized eval tasks |

*What connects production and evals?* The traces: they show failures, and each failure becomes a test.

**You can now:**

- describe the spans and attributes of an agent trace
- choose metrics and alerts for cost, latency, errors and loops
- measure quality without an answer key
- diagnose a metric change from example traces
- turn production failures into eval tasks

## Check your understanding

??? question "1. Which spans make up the trace of one agent session?"

    One for the agent run, and one for each model call and each tool call inside it.

??? question "2. Diagnose: cost per session rose 40% after a release, sessions are unchanged. What do you check?"

    Input tokens and turns per session by version. Large tool results, lost caching or extra turns are likely.

??? question "3. Spot the mistake: 'We copy production transcripts into the eval set as they are.'"

    They contain personal data. Anonymize them before you store them as eval tasks.

??? question "4. Why sample only a few percent of sessions for model grading?"

    Grading costs money. A random sample shows the quality trend at a small cost.

??? question "5. Name two quality signals that need no grader."

    Repeat contacts within 24 hours, and escalations or thumbs-down feedback.

??? question "6. Why are the OpenTelemetry GenAI names marked as subject to change?"

    The conventions have the status Development, so names can still change between versions.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next in the [curriculum plan](../../../coverage-plan.md): agent operations.

## Sources

Checked 2026-12-12. Alert values are a fictional example.

- [OpenTelemetry: Semantic conventions for generative AI (repository)](https://github.com/open-telemetry/semantic-conventions-genai) (agent spans, tool spans, status Development)
- [Anthropic: Demystifying evals for AI agents (2026-01-09)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
