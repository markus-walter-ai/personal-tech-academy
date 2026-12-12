# Interview solution

I start with the simplest option. If the steps are known, a workflow pattern fits: prompt chaining, routing, parallelization, orchestrator-workers or evaluator-optimizer. An agent pays off when the steps cannot be listed in advance, the result is worth more tokens and time, the model is good at the task, and mistakes can be caught. Several agents help mainly for broad work that splits into independent parallel parts; they cost many more tokens and fit poorly when parts share context or depend on each other.
