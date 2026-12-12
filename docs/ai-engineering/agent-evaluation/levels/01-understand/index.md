# Agent Evaluation: Understand

## What it is

An evaluation, or eval, is a repeatable test of an AI system on a fixed set of tasks. Normal unit tests expect the same output every time. An agent's output varies, and its path through many tool calls varies too. Evals deal with this: they run each task several times and score the results with graders. They show whether a new prompt, tool or model makes the agent better or worse.

!!! tip "Key idea"

    An eval replaces "it looked fine when I tried it" with numbers from many runs of real tasks.

## Overview

```mermaid
flowchart TD
    T[Tasks from<br/>real cases] --> R[Run each task<br/>several times]
    R --> G[Graders score<br/>each trial]
    G --> S[Scores: compare<br/>with the last version]
```

*What does an eval produce?* Scores per version, so that a change can be judged by evidence.

**Your path through this lesson** (30 minutes, no installation needed)

1. Why do agents need evals? (5 min)
2. What are tasks, trials and graders? (7 min)
3. Where do good tasks come from? (6 min)
4. Which kinds of graders exist? (6 min)
5. What is the difference between capability and regression evals? (6 min)

You need [The Agent Loop, Level 1](../../../agent-loop/levels/01-understand/index.md).

**Example used in this lesson:** the shop's support agent. It answers order questions and changes delivery addresses with the *Order Service*.

## Step 1: Why do agents need evals?

!!! tip "Key idea"

    Agents vary from run to run and fail in many small ways. Only many measured runs show the real quality.

| Problem | Why manual tests miss it |
|---|---|
| the same request gives different results | one good run proves little |
| a fix for one case breaks another | nobody retests all cases by hand |
| the agent says "done" but did nothing | the answer text looks correct |
| a new model version behaves differently | the change is invisible without a comparison |

*What do all rows have in common?* The problem only shows when you test many cases, many times, and check the real result.

??? question "Quick check: A developer tried a new prompt five times and it worked. Why is that not enough?"

    Five runs of one case do not cover other cases or rare failures. An eval set runs many cases several times.

## Step 2: What are tasks, trials and graders?

!!! tip "Key idea"

    A task defines what success means. A trial is one attempt. A grader decides whether the attempt succeeded.

!!! note "Definition: Task"

    A task is one test case with defined inputs and success criteria.

!!! note "Definition: Trial"

    A trial is one attempt at a task. Because results vary, each task runs in several trials.

| Term | Support agent example |
|---|---|
| task | "Change the address of order 43 to Hill Street 3." Success: the order has the new address. |
| trial | one run of the agent on this request |
| grader | code that reads order 43 from the Order Service after the run |
| transcript | the record of the trial: messages, tool calls, results |

*Why does the grader read the Order Service and not the answer?* The answer can say "done" when nothing changed.

??? question "Quick check: A task runs in 5 trials and passes 4 times. What does that tell you?"

    The agent can do the task, but not reliably. One of five customers would get a wrong result.

## Step 3: Where do good tasks come from?

!!! tip "Key idea"

    Start with 20 to 50 tasks from real requests and real failures. A small real set beats a large invented one.

| Source | Example task |
|---|---|
| support tickets | "Where is my order?" for an order in packing |
| known failures | the agent claimed a change but did not call the tool |
| manual checks you already do | change an address before shipping |
| edge cases and risks | change the address of an order that already shipped |

*Why real failures first?* They show where the agent breaks today. Each fixed failure then stays tested.

Anthropic's guidance: 20 to 50 simple tasks drawn from real failures is a great start.

??? question "Quick check: Why include a task where the correct result is a refusal?"

    The agent must also handle cases that it should not do, such as changing a shipped order. Otherwise it may learn to say yes to everything.

## Step 4: Which kinds of graders exist?

!!! tip "Key idea"

    Use code where you can, a model where judgment is needed, and people to check the model graders.

!!! note "Definition: LLM as judge"

    LLM as judge means a language model grades a result against a written rubric.

| Grader | Strength | Weakness |
|---|---|---|
| code | fast, cheap, same result every time | rigid; misses valid variations |
| model (LLM as judge) | handles open text and nuance | varies; costs money; needs calibration |
| person | best quality | slow and expensive |

*Which grader checks "the address changed"?* Code. *Which checks "the reply is polite"?* A model with a rubric, checked by people now and then.

??? question "Quick check: Why must a model grader be compared with human grades?"

    The model grader can be wrong in a consistent way. Human grades show whether its scores can be trusted.

## Step 5: What is the difference between capability and regression evals?

!!! tip "Key idea"

    Capability evals show what the agent cannot do yet. Regression evals protect what it already does well.

| Type | Expected pass rate | Use |
|---|---|---|
| capability eval | starts low | measure progress on hard tasks |
| regression eval | close to 100% | block changes that break working tasks |

*What happens to a capability task that passes reliably?* It moves into the regression set.

??? question "Quick check: A regression eval drops from 98% to 90% after a prompt change. What do you do?"

    Do not ship the change. Read the failing transcripts, then fix the prompt or the tasks.

## Putting it together

```mermaid
flowchart TD
    F[Real failure<br/>in support] --> T[New task with<br/>outcome check]
    T --> E[Eval runs on<br/>every change]
    E --> D{Scores worse<br/>than before?}
    D -->|yes| B[Block and read<br/>transcripts]
    D -->|no| S[Ship]
```

*How does the eval set grow?* Each real failure becomes a task, so the same failure cannot return unnoticed.

**You can now:**

- explain why agents need evals and not only manual tests
- define task, trial, grader and transcript
- build a first eval set from real requests and failures
- choose code, model or human graders
- separate capability evals from regression evals

## Check your understanding

??? question "1. What is the difference between a task and a trial?"

    A task is the test case with success criteria. A trial is one attempt at it; a task runs in several trials.

??? question "2. Why should a grader check the outcome and not the agent's final text?"

    The text can claim success that did not happen. The outcome shows the real state.

??? question "3. Spot the mistake: 'We wrote 500 tasks with a model, so our eval is complete.'"

    Invented tasks may miss real problems. Start with real requests and failures, and check the tasks by hand.

??? question "4. Name one strength and one weakness of LLM as judge."

    Strength: it grades open text and nuance. Weakness: it varies and must be calibrated with human grades.

??? question "5. Why should a regression eval pass almost 100%?"

    It contains tasks that already work. Any drop means a change broke something.

??? question "6. Where do the first 20 to 50 tasks come from?"

    From support tickets, known failures, manual checks that you already do, and risky edge cases.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace how trials are graded in [Level 2](../02-trace/index.md).

## Sources

Checked 2026-12-12.

- [Anthropic: Demystifying evals for AI agents (2026-01-09)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Claude API: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
