# Quiz solutions

- agent-loop-l1-history: The model API keeps no conversation. The model only knows what the current request contains, so the program resends the history.
- agent-loop-l1-error: A tool result with the ID of the tool call, marked is_error true, with a short specific error text. Every tool call needs a result.
