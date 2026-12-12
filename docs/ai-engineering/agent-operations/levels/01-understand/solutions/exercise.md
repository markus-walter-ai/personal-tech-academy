# Exercise solution

Budget: for example 15 turns and 200,000 tokens per session, plus a daily money limit per customer; at the limit the agent tells the customer that a person takes over, and logs the event. The 80-turn session would have stopped at turn 15.

Retries: 529 and 429 and timeouts are transient, retry with backoff and jitter (the SDK already does it; configure max_retries). 400 and 401 are not retried; fix the request or the key.

Restart: each task saves a checkpoint after every step; after the restart the runner skips finished steps. If the crash came after the change but before the save, the idempotent change tool with the same request ID changes nothing twice.

Validation: parse JSON, allow only known actions, check values such as numeric order IDs, check rights in code or in the Order Service; on failure ask the model again once or hand over.
