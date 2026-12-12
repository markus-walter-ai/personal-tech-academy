# Exercise solution

Routing workflow: call 1 classifies and returns two topics (delivery, billing); code runs the delivery check and payment check in parallel (calls 2 and 3, each with tool data from code); call 4 drafts the reply. Gate: the draft must mention the tracking status and the payment result; else one repair call. Limit: timeout per check, at most one repair. 4 to 5 calls, all decided by code.

Orchestrator-workers: call 1, the orchestrator reads the email and plans subtasks (tracking, payments); code runs two worker calls; call 4, the orchestrator writes the final reply. Gate: same content check. Limit: at most 3 subtasks. About 4 calls, but the plan varies per email.

Choice: for a frequent, known mix of topics the routing workflow is cheaper and testable; orchestrator-workers is better if the combinations vary a lot.
