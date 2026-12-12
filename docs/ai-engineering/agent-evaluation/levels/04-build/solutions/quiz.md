# Quiz solutions

- agent-evaluation-l4-gate: It passes when the current score is at least the baseline minus a tolerance. Real models vary between runs, so without a tolerance the gate would fail at random.
- agent-evaluation-l4-judge: The harness should never guess what the grader meant. Counting it as a failure with a note makes a broken grader visible instead of silently inflating scores.
