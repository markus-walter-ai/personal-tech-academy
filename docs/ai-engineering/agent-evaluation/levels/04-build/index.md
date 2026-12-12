# Agent Evaluation: Build

## What you will build

You build a small eval harness for the support agent, in plain Python. It defines tasks with outcome checks and grades each trial with code. It offers a model grader interface and computes pass@k and pass^k. A regression gate compares the score with a baseline. A fake agent stands in for the real one, so you need no API key. At the end you run the eval as a step in CI.

!!! tip "Key idea"

    An eval harness is ordinary test code: tasks, a runner, graders and a pass rule. Keep it small and run it often.

## Overview

```mermaid
flowchart TD
    S1[1. Define tasks<br/>with outcome checks] --> S2[2. Grade trials<br/>with code]
    S2 --> S3[3. Run k trials<br/>and score]
    S3 --> S4[4. Add a model<br/>grader interface]
    S4 --> S5[5. Gate changes<br/>in CI]
```

*How do the stages build on each other?* All functions live in `evals.py`; the CI step runs the same tests.

**Your path through this lesson** (45 minutes)

1. How do I define a task? (8 min)
2. How do I grade a trial with code? (8 min)
3. How do I run trials and compute scores? (10 min)
4. How do I plug in a model grader safely? (9 min)
5. How do I block regressions in CI? (10 min)

You need [Level 2](../02-trace/index.md), Python 3.11 or later and basic Python. **Lab used in this lesson:** `lab/` in this folder.

Set up once, from a local copy of this repository:

```sh title="Terminal: set up and test the lab"
cd docs/ai-engineering/agent-evaluation/levels/04-build/lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

On 2026-12-12 with Python 3.12 the result was `6 passed`.

## Step 1: How do I define a task?

!!! tip "Key idea"

    A task holds the input and a function that checks the final state. Rules for the path are optional fields.

```python title="evals.py (excerpt): task and trial"
@dataclass
class Trial:
    final_text: str
    tool_calls: list[str]
    state: dict                      # the world after the trial, e.g. orders

@dataclass
class Task:
    id: str
    prompt: str
    outcome: Callable[[dict], bool]  # checks the final state, not the text
    forbidden_tools: set = field(default_factory=set)
    max_tool_calls: int = 10
```

| Task in the tests | Outcome check |
|---|---|
| `change-address-43` | order 43 has the address Hill Street 3 |
| `status-43` | the address is unchanged; at most 2 tool calls |

*Why does the status task check that nothing changed?* A read-only request must not change data. That is part of its success.

??? question "Quick check: Where does the state come from with a real agent?"

    From a test copy of the Order Service, read after the trial. Each trial starts from the same clean data.

## Step 2: How do I grade a trial with code?

!!! tip "Key idea"

    Each grader returns true or false. A trial passes only if all graders pass.

```python title="evals.py (excerpt): code-based graders"
def grade(task: Task, trial: Trial) -> dict:
    return {
        "outcome": task.outcome(trial.state),
        "no_forbidden_tool": not task.forbidden_tools & set(trial.tool_calls),
        "within_budget": len(trial.tool_calls) <= task.max_tool_calls,
    }

def passed(grades: dict) -> bool:
    return all(grades.values())
```

| Test | Shows |
|---|---|
| `test_outcome_beats_the_final_text` | "Done" without the tool call fails |
| `test_path_checks` | a right outcome with a forbidden tool still fails |

*Why return a dict and not one boolean?* The report shows which grader failed. That speeds up the diagnosis.

??? question "Quick check: Why does the grader not check the exact order of tool calls?"

    Valid runs can use another order. Exact sequences make brittle tests.

## Step 3: How do I run trials and compute scores?

!!! tip "Key idea"

    Run every task k times with fixed seeds. Report pass@k and pass^k together.

```python title="evals.py (excerpt): runner and scores"
def run_suite(agent, tasks, k):
    return {t.id: [passed(grade(t, agent(t.prompt, seed=i))) for i in range(k)] for t in tasks}

def pass_at_k(results):
    return sum(any(r) for r in results.values()) / len(results)

def pass_hat_k(results):
    return sum(all(r) for r in results.values()) / len(results)
```

| Result with k = 8 (lab run) | Value |
|---|---|
| `change-address-43` | `[True, False, True, False, False, True, True, True]` |
| `status-43` | all `True` |
| pass@8 / pass^8 | 1.0 / 0.5 |

*What do the scores say?* Both tasks can succeed, but only half of the tasks succeed every time.

The fake agent skips the change tool in about 25% of trials. Fixed seeds make the run the same every time (`test_runs_are_reproducible`). A real model is not reproducible, so real runs need more trials.

??? question "Quick check: Why compute these scores per task first, not over all trials together?"

    One easy task with many trials would hide a hard task that always fails. Per-task scores show each case.

## Step 4: How do I plug in a model grader safely?

!!! tip "Key idea"

    Wrap the model call in code that enforces the format. Treat any unclear verdict as a failure.

```python title="evals.py (excerpt): model-based grader"
def judge(rubric, text, model_call):
    answer = model_call(f"Rubric:\n{rubric}\n\nReply to grade:\n{text}\n\n"
                        "Explain your reasoning, then end with one line: PASS or FAIL.")
    verdict = answer.strip().splitlines()[-1].strip()
    if verdict not in ("PASS", "FAIL"):
        return False, f"unparseable verdict: {verdict!r}"
    return verdict == "PASS", answer
```

| Design | Why |
|---|---|
| `model_call` is a parameter | tests use a fake; production passes a real API call |
| reasoning before the verdict | better and checkable grades |
| unclear verdict counts as failure | the harness never guesses |

*How do you know the judge is good?* Grade 30 to 50 replies by hand and compare. Fix the rubric where they disagree.

??? question "Quick check: Why keep the judge's full answer, not only the verdict?"

    The reasoning shows why it passed or failed a reply. You need it to calibrate the rubric.

## Step 5: How do I block regressions in CI?

!!! tip "Key idea"

    Store a baseline score. The CI step fails when the new score falls below it by more than a small tolerance.

```python title="evals.py (excerpt): regression gate"
def regression_gate(current: float, baseline: float, tolerance: float = 0.02) -> bool:
    return current >= baseline - tolerance
```

```yaml title=".github/workflows/evals.yml in your agent repository (sketch, not run here)"
on: pull_request
jobs:
  evals:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - run: pip install -r requirements.txt
      - run: python -m pytest -q evals/
```

| Choice | Recommendation |
|---|---|
| tolerance | small, such as 2 points; real runs vary |
| when to run | regression set on every pull request; full set nightly |
| cost | a real agent costs money per run; keep the PR set small |

*Why a tolerance?* A real model varies a little between runs. Without a tolerance the gate fails at random.

!!! warning "Secrets in CI"

    Real evals need an API key. Store it as a CI secret, and do not run it for pull requests from unknown forks.

??? question "Quick check: The baseline is 0.91 and the new score is 0.90. Does the gate pass with a tolerance of 0.02?"

    Yes. 0.90 is above 0.89. A score of 0.88 would fail.

## Putting it together

```mermaid
sequenceDiagram
    participant CI as CI job
    participant H as Harness
    participant A as Agent
    participant G as Graders
    CI->>H: run regression set, k trials
    H->>A: task prompt, seed
    A-->>H: transcript and state
    H->>G: grade outcome, rules, text
    G-->>H: pass or fail per grader
    H-->>CI: scores; gate passes or fails
```

*What did you build?* A tested harness that turns agent quality into numbers and blocks changes that make it worse.

**You can now:**

- define tasks with outcome checks and path rules
- grade trials with code and report each grader
- run k trials and compute pass@k and pass^k
- add a model grader that enforces its verdict format
- gate pull requests on a baseline score

## Check your understanding

??? question "1. Why does a task check the final state through a function?"

    Each task has its own success rule. A function can check any state, such as an order's address.

??? question "2. What does the lab's fake agent simulate, and why is it useful?"

    An agent that sometimes claims success without the tool call. It shows why outcome checks matter.

??? question "3. Spot the mistake: 'The eval CI job uses the production API key and runs on every fork PR.'"

    Fork PRs could steal the key or spend money. Use a limited secret and skip unknown forks.

??? question "4. Why are real eval runs less reproducible than the lab, and what do you do?"

    Real models vary between runs. Run more trials and use a tolerance in the gate.

??? question "5. When does a capability task move into the regression set?"

    When it passes reliably, so that a later change cannot break it unnoticed.

## Next steps

- Practice: [Exercise](exercises.yml) · [Quiz](assessment.yml) · [Interview](interview-questions.yml)
- Next: trace the agent in production in [Level 5](../05-operate/index.md).

## Sources

Checked 2026-12-12. The lab ran with Python 3.12: 6 tests passed. The CI workflow is a sketch and was not run.

- [Anthropic: Demystifying evals for AI agents (2026-01-09)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Claude API: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [Yao et al.: τ-bench (arXiv 2406.12045, 2024)](https://arxiv.org/abs/2406.12045)
