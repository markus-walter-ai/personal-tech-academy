# Quiz solutions

- agent-operations-l2-jitter: Many clients often fail at the same moment. Without a random part they would retry together and overload the service again; jitter spreads the retries.
- agent-operations-l2-ratelimit: Long agent contexts can hit the input or output token per minute limits before the request limit. A 429 can also mean the monthly spend cap is reached, where waiting does not help.
