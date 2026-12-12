# Agent Patterns: Decide

## What you will decide

You will choose the pattern for a new AI feature and record the choice so that others can check it. The decision covers three questions. How much should the model decide? Do several agents help? What limits and checks must exist? The result is a short decision record for the shop's new "late delivery" feature.

!!! tip "Key idea"

    A good pattern decision names the task's properties and the simplest pattern that fits. It also names the limits and the signal that would change it.

## Overview

```mermaid
flowchart TD
    T[1. Describe<br/>the task] --> C[2. Compare<br/>candidate patterns]
    C --> L[3. Set limits<br/>and checks]
    L --> R[4. Write the<br/>decision record]
```

*What is the order?* Task first, then patterns, then limits. The record comes last and holds all three.

**Your path through this lesson** (40 minutes, no installation needed)

1. Which properties of the task decide the pattern? (10 min)
2. How do candidate patterns compare for one task? (10 min)
3. Which limits and checks does each pattern need? (10 min)
4. How do you record and revisit the decision? (10 min)

You need [Level 2](../02-trace/index.md).

**Example used in this lesson:** the shop wants to answer "my delivery is late" messages. Today a person checks the Order Service, the carrier's tracking and the warehouse log, then writes to the customer. About 300 such messages arrive per day.

## Step 1: Which properties of the task decide the pattern?

!!! tip "Key idea"

    Describe the task with five properties before you look at any pattern.

!!! note "Definition: Decision record"

    A decision record is a short document that states a choice, its context, the options considered and the consequences.

| Property | Late delivery task |
|---|---|
| Are the steps known in advance? | mostly: check order, tracking, warehouse; sometimes more |
| Can parts run independently? | yes: the three checks do not depend on each other |
| Value and volume | medium value, 300 per day: cost per message matters |
| Cost of an error | wrong promise to a customer: medium; no money moves |
| Can results be checked? | yes: the reply must cite real tracking data |

*What do these answers suggest?* Mostly known steps and high volume favor a workflow, with a way out for unusual cases.

??? question "Quick check: Why does the volume of 300 messages per day matter?"

    The cost per message is paid 300 times a day. A pattern with 15 times the tokens quickly becomes expensive.

## Step 2: How do candidate patterns compare for one task?

!!! tip "Key idea"

    Compare at least three candidates on the same criteria, including the simplest one.

| Candidate | Fit | Main risk |
|---|---|---|
| A: routing + parallel checks + draft | covers the usual case cheaply and predictably | unusual cases fall through |
| B: one agent with three tools | handles unusual cases | variable cost; less predictable |
| C: lead agent + three subagents | parallel and flexible | many more tokens for a small task |

*Which candidate fits best?* A for the usual case. Unusual cases can go to B. C costs much more and adds nothing here.

!!! note "Definition: Escalation path"

    An escalation path sends cases that a pattern cannot handle to a more capable pattern or to a person.

The combination is common: a workflow for most messages and an escalation path for the rest. The router decides: "standard late delivery" or "other".

??? question "Quick check: Why is candidate C a poor fit, although the three checks are independent?"

    Each check is small. Subagents add their own contexts and planning, so the token cost rises far more than the benefit.

## Step 3: Which limits and checks does each pattern need?

!!! tip "Key idea"

    Every model decision needs a limit, and every reply needs a check before it reaches a customer.

| Part | Limit or check |
|---|---|
| router | at most one call; unknown category goes to the agent |
| parallel checks | timeout per check; a failed check is named in the draft |
| draft | gate: the reply must contain the real tracking status |
| agent (escalation) | at most 10 turns; no changing tools without approval |

*What do the limits protect?* Cost, time and the customer. A wrong promise is worse than a slower answer.

!!! warning "Measure before you decide on numbers"

    The limits above are starting values. Set real values from test runs with past messages.

??? question "Quick check: The tracking check times out. What should the reply do?"

    Say that the tracking data is not available now. It must not guess a delivery date.

## Step 4: How do you record and revisit the decision?

!!! tip "Key idea"

    Write the record in one page and name the signal that would change the decision.

```markdown title="Decision record: late delivery replies (sketch)"
Context: 300 late-delivery messages per day; three independent checks.
Decision: routing + parallel checks + gated draft; "other" escalates to one agent.
Options considered: one agent for all; lead agent with subagents.
Consequences: low, predictable cost; unusual cases cost more but are rare.
Limits: router 1 call, checks 5 s timeout, agent 10 turns, no changes without approval.
Revisit when: more than 20% of messages escalate, or a model change makes agents cheaper.
```

| Revisit signal | Possible new decision |
|---|---|
| more than 20% escalate | widen the workflow or use the agent for all |
| complaints about wrong dates | stricter gate or a human review step |
| agent cost drops a lot | test the agent for all messages |

*Why name the revisit signals now?* A measurable trigger avoids endless debates later.

??? question "Quick check: What belongs under 'Options considered'?"

    The serious alternatives and why each was not chosen, so that readers can check the reasoning.

## Putting it together

| Step | Result for the late delivery feature |
|---|---|
| task properties | mostly known steps, independent checks, high volume |
| candidates | workflow, one agent, multi-agent |
| decision | workflow with escalation to one agent |
| limits and revisit | turn and time limits; revisit at 20% escalations |

*What made the decision checkable?* Explicit properties, compared candidates, limits and a revisit signal.

**You can now:**

- describe a task with five properties that decide the pattern
- compare candidate patterns, including the simplest
- combine a workflow with an escalation path
- set limits and checks for each part
- write a decision record with revisit signals

## Check your understanding

??? question "1. Name the five task properties used in this lesson."

    Known steps, independent parts, value and volume, cost of an error, and whether results can be checked.

??? question "2. What is an escalation path?"

    A route that sends cases a pattern cannot handle to a more capable pattern or to a person.

??? question "3. Spot the mistake: 'We chose multi-agent because the three checks are independent.'"

    Independence alone is not enough. The parts must also be large and valuable enough to pay for the extra tokens.

??? question "4. Why should limits be set from test runs?"

    Guessed values may be too tight or too loose. Past messages show the real number of turns and the real times.

??? question "5. What makes a revisit signal useful?"

    It is measurable, such as an escalation rate, so the team knows when to reopen the decision.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next in the [curriculum plan](../../../coverage-plan.md): agent security.

## Sources

Checked 2026-12-12. The task numbers and limits are a fictional example.

- [Anthropic: Building effective agents (2024-12-19)](https://www.anthropic.com/engineering/building-effective-agents)
- [Anthropic: How we built our multi-agent research system (2025-06-13)](https://www.anthropic.com/engineering/multi-agent-research-system)
