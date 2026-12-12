"""A robust runner for agent steps (lab for Agent operations, Level 4).

It enforces a budget, retries transient errors with backoff, saves a checkpoint
after every step, and validates model output before the program uses it.
"""
import json
import random
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path


class BudgetExceeded(Exception):
    pass


class TransientError(Exception):
    """An error that may succeed on retry, e.g. HTTP 429, 529 or a timeout."""


@dataclass
class Budget:
    max_turns: int = 15
    max_tokens: int = 200_000
    turns: int = 0
    tokens: int = 0

    def charge(self, tokens: int) -> None:
        self.turns += 1
        self.tokens += tokens
        if self.turns > self.max_turns or self.tokens > self.max_tokens:
            raise BudgetExceeded(f"turns={self.turns} tokens={self.tokens}")


def with_retries(call, attempts: int = 4, base: float = 0.5, sleep=time.sleep, rng=random.random):
    """Retry transient errors with exponential backoff and jitter. Other errors pass through."""
    for attempt in range(attempts):
        try:
            return call()
        except TransientError:
            if attempt == attempts - 1:
                raise
            sleep(base * 2 ** attempt * (0.5 + rng()))


@dataclass
class Checkpoint:
    task_id: str
    done_steps: list = field(default_factory=list)
    results: dict = field(default_factory=dict)

    def save(self, folder: Path) -> None:
        path = Path(folder) / f"{self.task_id}.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self)))
        tmp.replace(path)  # atomic: a crash never leaves half a file

    @classmethod
    def load(cls, folder: Path, task_id: str) -> "Checkpoint":
        path = Path(folder) / f"{task_id}.json"
        return cls(**json.loads(path.read_text())) if path.exists() else cls(task_id)


def run_steps(task_id: str, steps: dict, folder: Path) -> dict:
    """Run named steps in order. After a crash, a new call skips the steps already done."""
    cp = Checkpoint.load(folder, task_id)
    for name, step in steps.items():
        if name in cp.done_steps:
            continue
        cp.results[name] = step()
        cp.done_steps.append(name)
        cp.save(folder)
    return cp.results


ALLOWED_ACTIONS = {"reply", "escalate", "change_address"}


def validate_decision(raw: str) -> dict:
    """Parse and check a model's JSON decision. Raise ValueError instead of guessing."""
    data = json.loads(raw)
    if data.get("action") not in ALLOWED_ACTIONS:
        raise ValueError(f"unknown action {data.get('action')!r}")
    if data["action"] == "change_address" and not str(data.get("order_id", "")).isdigit():
        raise ValueError("change_address needs a numeric order_id")
    return data
