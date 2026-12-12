# Exercise solution

Properties: steps are known (order, return status, payment); the three checks are independent; 80 per day, medium volume; error cost high, money moves; results can be checked against data.

Candidates: A workflow with parallel checks and a rule in code for clear cases; B one agent with tools and an approval step; C multi-agent, too costly and no benefit.

Decision: A. Code approves only clear cases (return received, amount matches); every other case goes to a person with a model-written summary. Limits: check timeouts, no refund tool for the model, human approval for exceptions.

Record: context, decision, options considered (B rejected because the money decision should stay rule-based; C rejected for cost), consequences, limits. Revisit when more than 30% of cases need a person, or when refund errors appear in audits.
