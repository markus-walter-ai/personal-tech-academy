# Exercise solution

Peak: 80 x 6 x 8,000 = 3,840,000 input tokens per minute, almost twice the limit of 2,000,000.

Measures: request a higher limit early; clear old tool results and shorten tool results to cut tokens per call; use prompt caching for the stable prefix (check whether cached tokens count toward the limit); queue sessions so bursts wait briefly instead of failing; set budgets so loops cannot eat capacity.

Prompt: do not ship it right before the event. Run evals and a 5% canary on a normal day, then decide; keep the rollback switch ready.

Outage plan: SDK retries and the queue absorb short overloads; for a long outage switch to a fallback model only if it passed the evals; otherwise the agent says so and hands over to people, who are staffed for the event. Afterwards, review queue size, budgets and the incident.
