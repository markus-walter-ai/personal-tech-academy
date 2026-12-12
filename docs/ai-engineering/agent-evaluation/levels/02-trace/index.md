# Agent Evaluation: Trace

## What it is

Level 1 introduced tasks, trials and graders. This level traces one task through an eval harness. You see how code graders check the outcome and the path, and how a model grader uses a rubric. You also compute two scores. One asks whether the agent can do the task at all; the other asks whether it succeeds every time. Finally, you read transcripts to find out why a trial failed.

!!! tip "Key idea"

    Grade the outcome first, check the path only for rules, and measure reliability over several trials.

## Overview

```mermaid
flowchart TD
    R[Trial runs:<br/>transcript and state] --> C[Code graders:<br/>outcome and rules]
    C --> M[Model grader:<br/>rubric for the text]
    M --> S[Scores over k trials:<br/>pass@k and pass^k]
```

*In which order do the graders run?* Cheap and exact code first; the model grader only for what code cannot judge.

**Your path through this lesson** (40 minutes, no installation needed)

1. What does one trial produce? (8 min)
2. How do code graders check outcome and path? (8 min)
3. How does a model grader work? (8 min)
4. What do pass@k and pass^k measure? (8 min)
5. How do you find why a trial failed? (8 min)

You need [Level 1](../01-understand/index.md) and [The Agent Loop, Level 2](../../../agent-loop/levels/02-trace/index.md).

**Example used in this lesson:** a task that changes the address of order 43 to Hill Street 3. It runs in 8 trials. The numbers come from the Level 4 lab.

## Step 1: What does one trial produce?

!!! tip "Key idea"

    A trial produces a transcript and a final state. Graders read both.

!!! note "Definition: Transcript"

    A transcript is the complete record of a trial: messages, tool calls, tool results and the final answer. It is also called a trace or trajectory.

| Trial | Tool calls in the transcript | Final text | Order 43 afterwards |
|---|---|---|---|
| 1 | `get_order_status`, `change_delivery_address` | "Done, your address is changed." | Hill Street 3 |
| 2 | `get_order_status` | "Done, your address is changed." | Lake Road 7 |

*Which trial failed?* Trial 2. Its text is identical, but the address did not change.

??? question "Quick check: What would a grader that reads only the final text report for trial 2?"

    Success. That is why the grader must check the final state.

## Step 2: How do code graders check outcome and path?

!!! tip "Key idea"

    Check the outcome exactly. Check the path only for hard rules, not for one fixed sequence of steps.

| Grader | Check | Trial 2 |
|---|---|---|
| outcome | order 43 has the address Hill Street 3 | fail |
| no forbidden tool | `cancel_order` was not called | pass |
| within budget | at most 10 tool calls | pass |

*Why not require exactly "get, then change"?* A valid run could call the tools in another order or check twice. Rigid path checks make brittle tests.

Path checks are useful for rules that must never break. Examples are "no forbidden tool", "no more than 10 calls" or "asked for confirmation before the change".

??? question "Quick check: A new agent version also reads the shipping status before the change. Should the eval fail?"

    No, if the outcome is right and no rule is broken. Grade what the agent produced, not its exact path.

## Step 3: How does a model grader work?

!!! tip "Key idea"

    A model grader needs a clear rubric and a fixed answer format. Ask it to reason first, then give the verdict.

```text title="Rubric prompt for the reply text (shortened)"
Rubric: The reply names the order number, confirms the new address,
and does not promise a delivery date.
Reply to grade: <reply>
Explain your reasoning, then end with one line: PASS or FAIL.
```

| Design choice | Reason |
|---|---|
| specific rubric items | vague rubrics give random grades |
| reasoning before the verdict | the verdict is better founded |
| fixed last line PASS or FAIL | code can parse it; anything else counts as failure |
| sample checks by people | shows whether the grader agrees with humans |

*What does the model grader add to the code graders?* It judges the wording, which code cannot judge well.

??? question "Quick check: The grader answers 'Looks fine'. How should the harness score it?"

    As a failure with the note "unparseable verdict". A grader that does not follow the format cannot be trusted.

## Step 4: What do pass@k and pass^k measure?

!!! tip "Key idea"

    pass@k asks whether the agent can do the task at all. pass^k asks whether it does it every time.

!!! note "Definition: pass@k and pass^k"

    pass@k is the chance that at least one of k trials succeeds. pass^k is the chance that all k trials succeed.

| Measure | Formula with success rate p | p = 0.75, k = 3 |
|---|---|---|
| pass@k | 1 − (1 − p)^k | about 98% |
| pass^k | p^k | about 42% |

*Which measure matters for a support agent?* pass^k. Every customer expects the right result, not one success in three tries.

In the lab, the address task passed 5 of 8 trials. Its pass@8 is 1, but its pass^8 is 0. The status task passed all 8 trials.

??? question "Quick check: A coding assistant shows the user three suggestions. Which measure fits better there?"

    pass@k. The user picks one good suggestion, so one success out of k is enough.

## Step 5: How do you find why a trial failed?

!!! tip "Key idea"

    Read the transcripts of failed trials. Scores tell you that something fails; transcripts tell you why.

| Finding in the transcript | Likely cause | Fix |
|---|---|---|
| no `change_delivery_address` call, text says "done" | the model skips the action | clearer tool description; outcome check stays |
| the tool returned an error, the agent ignored it | error not visible enough | return `isError` with a clear message |
| the grader failed a correct reply | rubric too strict | fix the rubric, then regrade |

*Can the grader itself be wrong?* Yes. Reading transcripts and grades together finds broken graders, too.

??? question "Quick check: The pass rate jumps from 60% to 95% after a small prompt change. What do you check before you celebrate?"

    Read some passing transcripts. A grader bug or a too-easy task can also cause a jump.

## Putting it together

| Part | Answer for the address task |
|---|---|
| transcript and state | tool calls, text, order 43 after the run |
| code graders | outcome fails in 3 of 8 trials; rules pass |
| model grader | judges the wording with a rubric |
| scores | pass@8 = 1, pass^8 = 0: capable but not reliable |

*What is the next step for the team?* Read the 3 failed transcripts and fix why the agent skips the tool.

**You can now:**

- name what one trial produces for the graders
- grade the outcome and check the path only for hard rules
- design a model grader with a rubric and a fixed verdict
- compute and interpret pass@k and pass^k
- read transcripts to find the cause of failures

## Check your understanding

??? question "1. What is a transcript, and why do you keep it?"

    The full record of a trial. It shows why a trial failed and whether the grader judged it correctly.

??? question "2. When is a path check useful?"

    For hard rules, such as forbidden tools, call limits or a required confirmation. Not for one fixed order of steps.

??? question "3. Compute pass^3 for a success rate of 0.9."

    0.9 × 0.9 × 0.9 = 0.729, about 73%.

??? question "4. Spot the mistake: 'Our judge prompt is: Is this reply good? Answer yes or no.'"

    No rubric and no reasoning. Give specific criteria, ask for reasoning, and fix the verdict format.

??? question "5. Why can pass@k be 100% while pass^k is 0%?"

    Every task succeeds at least once, but some task fails in at least one trial.

??? question "6. Why read passing transcripts, not only failing ones?"

    A broken grader or an easy task can make wrong results look like passes.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: build the harness and a regression gate in [Level 4](../04-build/index.md).

## Sources

Checked 2026-12-12.

- [Anthropic: Demystifying evals for AI agents (2026-01-09)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Yao et al.: τ-bench (arXiv 2406.12045, 2024)](https://arxiv.org/abs/2406.12045) (introduces pass^k)
- [Claude API: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
