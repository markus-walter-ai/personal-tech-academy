"""A small evaluation harness for the support agent (lab for Agent evaluation, Level 4).

An eval suite is a list of tasks. Each task runs k times (trials). Graders score each trial.
"""
import random
from dataclasses import dataclass, field
from typing import Callable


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


def grade(task: Task, trial: Trial) -> dict:
    """Code-based graders: outcome first, then simple checks on the path."""
    return {
        "outcome": task.outcome(trial.state),
        "no_forbidden_tool": not task.forbidden_tools & set(trial.tool_calls),
        "within_budget": len(trial.tool_calls) <= task.max_tool_calls,
    }


def passed(grades: dict) -> bool:
    return all(grades.values())


def run_suite(agent, tasks: list[Task], k: int) -> dict[str, list[bool]]:
    """Run every task k times. Returns task id -> list of pass/fail per trial."""
    return {t.id: [passed(grade(t, agent(t.prompt, seed=i))) for i in range(k)] for t in tasks}


def pass_at_k(results: dict[str, list[bool]]) -> float:
    """Share of tasks with at least one passing trial."""
    return sum(any(r) for r in results.values()) / len(results)


def pass_hat_k(results: dict[str, list[bool]]) -> float:
    """Share of tasks where all trials pass (pass^k): a reliability measure."""
    return sum(all(r) for r in results.values()) / len(results)


def regression_gate(current: float, baseline: float, tolerance: float = 0.02) -> bool:
    """True if the current score is not worse than the baseline minus a tolerance."""
    return current >= baseline - tolerance


def judge(rubric: str, text: str, model_call) -> tuple[bool, str]:
    """Model-based grader. The model must reason first, then end with PASS or FAIL."""
    answer = model_call(f"Rubric:\n{rubric}\n\nReply to grade:\n{text}\n\n"
                        "Explain your reasoning, then end with one line: PASS or FAIL.")
    verdict = answer.strip().splitlines()[-1].strip()
    if verdict not in ("PASS", "FAIL"):
        return False, f"unparseable verdict: {verdict!r}"
    return verdict == "PASS", answer


def fake_agent(prompt: str, seed: int, fail_rate: float = 0.25) -> Trial:
    """Stands in for a real agent. Sometimes it claims success without calling the tool."""
    state = {"43": {"address": "Lake Road 7"}}
    if "address" in prompt:
        if random.Random(seed).random() < fail_rate:
            return Trial("Done, your address is changed.", ["get_order_status"], state)
        state["43"]["address"] = "Hill Street 3"
        return Trial("Done, your address is changed.", ["get_order_status", "change_delivery_address"], state)
    return Trial("Order 43 is in packing.", ["get_order_status"], state)
