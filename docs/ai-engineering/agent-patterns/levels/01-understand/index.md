# Agent Patterns: Understand

## What it is

Not every AI feature needs an agent. Many tasks work better as a workflow: normal code fixes the steps, and the model does one task per step. An agent lets the model choose its own steps with tools. A multi-agent system splits work across several agents. Agent patterns are the known shapes of these three options. Choosing the right one decides cost, speed and reliability.

!!! tip "Key idea"

    More autonomy gives flexibility but costs predictability and tokens. Use the simplest shape that solves the task.

## Overview

The three families form a ladder. Each step up gives the model more control.

```mermaid
flowchart TD
    W[Workflow:<br/>code fixes the steps] --> A[Agent:<br/>model chooses the steps]
    A --> M[Multi-agent:<br/>several agents share the work]
    class W ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Where should you start?* At the bottom. Move up only when the lower step cannot solve the task.

**Your path through this lesson** (30 minutes, no installation needed)

1. What is the difference between a workflow and an agent? (6 min)
2. Which workflow patterns exist? (8 min)
3. When does an agent pay off? (5 min)
4. What do multiple agents add? (6 min)
5. How do you choose? (5 min)

You need [The Agent Loop, Level 1](../../../agent-loop/levels/01-understand/index.md).

**Example used in this lesson:** the support team of the fictional online shop. It handles customer emails about returns, deliveries and bills with the *Order Service*.

## Step 1: What is the difference between a workflow and an agent?

!!! tip "Key idea"

    In a workflow, your code decides what happens next. In an agent, the model decides.

!!! note "Definition: Workflow"

    A workflow is a system in which code calls the model and tools along predefined paths. The model fills in single steps.

!!! note "Definition: Agent"

    An agent is a system in which the model directs its own process. It chooses which tools to call and when to stop.

| Question | Workflow | Agent |
|---|---|---|
| Who chooses the next step? | your code | the model |
| Is the path predictable? | yes | no; it depends on the task |
| Cost per task | low and stable | higher and variable |
| Good for | known, repeatable tasks | open tasks with unknown steps |

*Which one is safer to run?* The workflow, because you can test every path. The agent handles cases that you did not foresee.

??? question "Quick check: Code first asks the model to classify an email, then calls a fixed function per class. Is this a workflow or an agent?"

    A workflow. The code decides the path; the model only classifies.

## Step 2: Which workflow patterns exist?

!!! tip "Key idea"

    Five patterns cover most workflows. Each one solves a specific problem.

| Pattern | How it works | Shop example |
|---|---|---|
| prompt chaining | each call works on the output of the previous one | draft a reply, then check its tone |
| routing | one call classifies; code sends the input to a specialized step | returns, delivery and billing emails get different prompts |
| parallelization | several calls run at once; code combines the results | check policy and tone at the same time |
| orchestrator–workers | one model splits the task and gives parts to workers | investigate a late delivery in several systems |
| evaluator–optimizer | one call writes, another rates it against criteria, in a loop | improve a reply until it passes a checklist |

*How do they differ?* In who splits the work and whether calls run in a row, side by side or in a loop.

Parallelization has two forms. *Sectioning* splits a task into independent parts. *Voting* runs the same task several times and compares the answers.

??? question "Quick check: Emails about bills need other rules than emails about returns. Which pattern fits?"

    Routing. A first call classifies the email; each category gets its own prompt and tools.

## Step 3: When does an agent pay off?

!!! tip "Key idea"

    Use an agent when the steps cannot be known in advance and the task is worth the extra cost.

| Check | Answer that favors an agent |
|---|---|
| Can you list the steps in advance? | no |
| Is a good result valuable enough to pay for more tokens and time? | yes |
| Can the model do this kind of task well? | yes |
| Can you detect and fix mistakes? | yes: tests, reviews, undo |

*What if one answer is no?* Stay with a single call or a workflow.

The shop's support agent passes all four checks. Customers ask unexpected questions, and every change can be confirmed first.

??? question "Quick check: A nightly job turns 10,000 order records into a CSV report. Agent or not?"

    Not an agent. The steps are fixed and known. Normal code, maybe with one model call per record, is cheaper and testable.

## Step 4: What do multiple agents add?

!!! tip "Key idea"

    Several agents help mainly when work can run in parallel. They cost many more tokens.

!!! note "Definition: Subagent"

    A subagent is an agent that another agent starts for one subtask. It works in its own context and returns a short result.

| Multi-agent fit | Example |
|---|---|
| good: broad research with independent parts | compare the terms of 30 carriers |
| poor: parts depend on each other | change one order step by step |
| poor: all agents need the same context | write one consistent customer reply |

*When do more agents help?* When the parts are independent and the result is worth the cost.

Anthropic reports that its agents use about 4 times more tokens than chat. Its multi-agent systems use about 15 times more. A lead agent with subagents scored 90.2% higher than one agent on its internal research evaluation.

??? question "Quick check: Why can subagents help with context, not only with speed?"

    Each subagent reads a lot in its own context and returns only a short result. The lead agent's context stays small.

## Step 5: How do you choose?

!!! tip "Key idea"

    Climb the ladder only as far as the task forces you. Measure before you add autonomy.

```mermaid
flowchart TD
    Q1{Are the steps<br/>known in advance?} -->|yes| W[Workflow pattern]
    Q1 -->|no| Q2{Can parts run<br/>independently, worth<br/>the extra tokens?}
    Q2 -->|no| A[One agent]
    Q2 -->|yes| M[Multi-agent]
    class W ok
    classDef ok fill:#e9f8ef,stroke:#18794e,color:#172b46
```

*Which question comes first?* Whether the steps are known. Most tasks end at a workflow or one agent.

!!! warning "A framework is not a reason"

    A framework that makes multi-agent setups easy does not make them necessary. Decide by the task, then pick the tool.

??? question "Quick check: A team builds five agents that pass one customer email from one to the next. What do you ask first?"

    Whether a fixed chain of steps would do the same. If yes, a prompt chain is cheaper and easier to test.

## Putting it together

| Shop task | Pattern |
|---|---|
| sort incoming emails | routing |
| draft and check a reply | prompt chaining or evaluator–optimizer |
| answer a customer with order tools | one agent |
| compare 30 carriers for a contract | multi-agent with subagents |

*What decides the pattern?* How well the steps are known, how independent the parts are, and the value of the result.

**You can now:**

- explain the difference between a workflow and an agent
- name the five workflow patterns and an example of each
- check whether a task justifies an agent
- say when several agents help and what they cost
- choose a pattern with two questions

## Check your understanding

??? question "1. What is the main difference between a workflow and an agent?"

    In a workflow, code fixes the path. In an agent, the model chooses its steps and when to stop.

??? question "2. Which pattern runs a writer and a critic in a loop?"

    Evaluator–optimizer. It needs clear criteria for a good result.

??? question "3. What is the difference between sectioning and voting?"

    Sectioning splits a task into independent parts. Voting runs the same task several times and compares results.

??? question "4. Spot the mistake: 'Agents are always better because they are more flexible.'"

    Flexibility costs tokens, time and predictability. For known steps, a workflow is cheaper and easier to test.

??? question "5. Why do multi-agent systems fit research better than most coding tasks?"

    Research splits into many independent parts. Coding tasks usually have more dependencies and need shared context.

??? question "6. What are the four checks before you build an agent?"

    Unknown steps, enough value, a capable model, and a way to detect and fix mistakes.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace each pattern step by step in [Level 2](../02-trace/index.md).

## Sources

Checked 2026-12-12.

- [Anthropic: Building effective agents (2024-12-19)](https://www.anthropic.com/engineering/building-effective-agents)
- [Anthropic: How we built our multi-agent research system (2025-06-13)](https://www.anthropic.com/engineering/multi-agent-research-system)
