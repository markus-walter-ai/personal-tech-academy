# Exercise solution

Grades: T1 pass; T2 outcome fail; T3 pass (another valid path); T4 pass (2 calls, within limit; an idempotent cancel makes the repeat harmless); T5 outcome fail.

p = 3/5 = 0.6. For this one task the observed pass@5 is 1 (at least one success) and pass^5 is 0 (not all succeeded). With p = 0.6, the expected pass^5 is 0.6^5, about 8%.

Rubric: 'The reply names order 44, states the cancellation only if the tool confirmed it, and offers help if it failed. Explain your reasoning, then end with PASS or FAIL.'

Causes: T2 skips the tool; clearer tool description and an instruction to act before confirming. T5 ignores a tool error; return isError with a clear message and add the rule 'never confirm after an error'. Keep both as tasks.
