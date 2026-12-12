# Quiz solutions

- agent-operations-l1-retry: Retry transient errors such as rate limits (429), overloads (529) and timeouts, with backoff. Do not retry invalid requests (400) or authentication errors (401); they will not succeed without a fix.
- agent-operations-l1-checkpoint: A checkpoint is saved progress of a task, such as finished steps and results, so a restarted process continues. A crash after a change but before the save repeats that change; an idempotent tool with a request ID makes the repeat harmless.
