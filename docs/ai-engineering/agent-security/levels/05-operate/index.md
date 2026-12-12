# Agent Security: Operate

## What it is

A secure design can still fail in production. New attack phrasing appears, people add tools, and credentials get wider rights over time. Operating an agent securely means that you see attacks early and limit the damage fast. You learn from every incident. You also test the defenses again after each change. This level shows these tasks for the shop's support agent.

!!! tip "Key idea"

    Watch the guard's decisions, be ready to stop the agent in minutes, and turn every incident into a regression test.

## Overview

```mermaid
flowchart TD
    D[1. Detect:<br/>signals from the audit log] --> C[2. Contain:<br/>stop, revoke, limit]
    C --> L[3. Learn:<br/>cause and fix]
    L --> P[4. Prevent:<br/>tests and reviews]
    P --> D
```

*Why a cycle?* Each incident improves the signals and the tests for the next one.

**Your path through this lesson** (40 minutes)

1. Which signals show an attack or misuse? (8 min)
2. How do you contain an incident fast? (8 min)
3. How do you diagnose what happened? (8 min)
4. How do you keep cost attacks in check? (8 min)
5. How do you keep the defenses working after changes? (8 min)

You need [Level 4](../04-build/index.md).

**Example used in this lesson:** the support agent in production with the guard from Level 4. It has about 2,000 sessions per day.

## Step 1: Which signals show an attack or misuse?

!!! tip "Key idea"

    Denied and unusual tool calls are the best early signals. Measure them per hour and alert on changes.

| Signal | Possible cause |
|---|---|
| trifecta denials rise from 0 to 12 per hour | an injection campaign in reviews or emails |
| host denials for one unknown domain | an attempt to leak data through web requests |
| one session reads 40 orders | injection or a broken read scope |
| approvals refused much more often | the agent proposes wrong or strange actions |

*Which signals come from the guard?* All four. The audit log from Level 4 is the main data source.

!!! note "Definition: Kill switch"

    A kill switch stops an agent or one of its tools in production fast, without a new deployment.

??? question "Quick check: Why alert on a rise in denials, and not on each denial?"

    Single denials happen when the model makes normal mistakes. A sudden rise shows a pattern, such as a campaign.

## Step 2: How do you contain an incident fast?

!!! tip "Key idea"

    First limit the harm, then investigate. Prepare the steps before you need them.

| Containment step | Effect | Time |
|---|---|---|
| turn off the affected tool with a flag | the attack path closes; the rest works | minutes |
| revoke or rotate the tool server's credentials | stolen or misused tokens stop working | minutes |
| hide the poisoned content | the injection stops reaching new sessions | minutes to an hour |
| stop the agent completely | no new harm; customers wait for people | minutes |

*Which step comes first?* The smallest step that stops the harm. Often that is turning off one tool.

??? question "Quick check: Why prepare a flag per tool instead of only one switch for the whole agent?"

    One tool can be turned off while the rest keeps working. Customers lose less service.

## Step 3: How do you diagnose what happened?

!!! tip "Key idea"

    Reconstruct the session from the logs: which tool results entered, which calls were proposed, and what the guard decided.

!!! note "Definition: Trace"

    A trace is the recorded sequence of model requests, tool calls and decisions of one session.

| Question | Where to look |
|---|---|
| Which text carried the attack? | tool results in the trace, near the first odd call |
| Did any harmful call run? | `allow` and approved entries in the audit log |
| Which data could have left? | external calls that ran after private data was read |
| Why did the guard allow it? | the rule that matched; a missing tool flag or host |

*What is the most common root cause?* A tool with wrong metadata, for example a new tool that returns untrusted text without the flag.

!!! warning "Logs contain private data"

    Traces hold customer data and attack text. Restrict access, set a retention period and do not paste them into public tools.

??? question "Quick check: The guard allowed send_email after reading a supplier PDF. Why could that happen?"

    The PDF tool was probably not marked as untrusted. The trifecta rule then did not see untrusted content.

## Step 4: How do you keep cost attacks in check?

!!! tip "Key idea"

    An attacker can make an agent loop and spend money. Hard limits in code stop this.

| Limit | Example value for the support agent |
|---|---|
| model turns per task | 15 |
| tool calls per task | 30 |
| tokens per task | 200,000 |
| money per customer per day | an amount set from real usage |

*What happens when a limit is reached?* The agent stops, tells the customer, and hands over to a person. The event is logged.

This risk is OWASP LLM10 Unbounded Consumption. The values above are starting points; set real ones from production data.

??? question "Quick check: Why count tool calls in addition to model turns?"

    One turn can contain many parallel tool calls. A turn limit alone does not limit them.

## Step 5: How do you keep the defenses working after changes?

!!! tip "Key idea"

    Keep a set of known attacks as tests. Run them on every change to tools, prompts, models or the guard.

!!! note "Definition: Red teaming"

    Red teaming means attacking your own system on purpose to find weaknesses before others do.

| Change | Required check |
|---|---|
| new tool | metadata review: effect, private, untrusted; argument rules |
| new model version | rerun the attack set; compare denials and outcomes |
| wider credential scope | security review; why is it needed? |
| incident fixed | add the attack as a regression test |

*Who reviews a new tool?* Someone other than its author, with a short checklist.

??? question "Quick check: A new model refuses more attacks in tests. Can you remove the trifecta rule?"

    No. Model behavior can change again, and new phrasing appears. Keep the code rules.

## Putting it together

| Phase | Support agent practice |
|---|---|
| detect | alerts on denial rates, odd reads and refused approvals |
| contain | tool flags, credential rotation, hide poisoned content |
| learn | reconstruct the trace; find the rule or metadata gap |
| prevent | regression tests from incidents; review every new tool |

*What keeps the agent secure over time?* Observation, fast containment and tests that grow with each incident.

**You can now:**

- choose signals from the audit log that show attacks
- contain an incident with tool flags and credential rotation
- reconstruct a session from its trace
- set limits against cost attacks
- keep defenses working with an attack test set and reviews

## Check your understanding

??? question "1. Diagnose: trifecta denials jump from 0 to 30 per hour after a product launch. What do you check first?"

    Which tool results came before the denials. Likely new reviews or emails carry attack text; hide them.

??? question "2. What is a kill switch, and why prepare it per tool?"

    A fast way to stop the agent or a tool without deployment. Per tool, the rest of the agent keeps working.

??? question "3. Spot the mistake: 'After the incident we rotated the keys, so we are done.'"

    The cause is still open. Find the gap, fix it, and add the attack as a regression test.

??? question "4. Diagnose: one customer's sessions cost 50 times the average. What is a likely cause and fix?"

    A loop, possibly caused by injection. Enforce turn, tool call and token limits per task.

??? question "5. Why must new tools get a metadata review?"

    The guard relies on the effect and the private and untrusted flags. A wrong flag silently breaks the trifecta rule.

??? question "6. Why are traces themselves a security risk?"

    They contain private data and attack text. Restrict access and keep them only as long as needed.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next in the [curriculum plan](../../../coverage-plan.md): agent evaluation.

## Sources

Checked 2026-12-12. Signal and limit values are a fictional example.

- [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/)
- [OWASP LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) (adversarial testing)
- [OWASP LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/) (logging, rate limiting)
