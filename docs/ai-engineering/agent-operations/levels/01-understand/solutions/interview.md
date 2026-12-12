# Interview solution

Every task gets a budget on turns, tokens, money and time, and reaching it leads to a controlled handover. Model and tool calls get timeouts and retries with backoff and jitter, but only for transient errors like 429, 529 and timeouts, and only one retry layer. Progress is saved in checkpoints after each step, and changing tools are idempotent so a resumed task cannot repeat a change. Model output is validated in code, format, values and rights, before the program acts on it.
