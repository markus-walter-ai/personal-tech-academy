# Exercise solution

State: request (caller), order_id and amount (understand, model with structured output), return_received (check_return, tool), approved (approve, person), reply (pay, refuse or confirm).

Nodes: understand (model), check_return (tool: warehouse), approve (person via interrupt), pay (tool: payment, idempotent with the thread ID), refuse (code), confirm (code or model for the wording).

Edges: START -> understand -> check_return; check_return: not received -> refuse, received -> amount check; amount <= 100 -> pay, > 100 -> approve; approve: yes -> pay, no -> refuse; pay -> confirm -> END; refuse -> END.

Checkpointer: needed because the run pauses at approve, maybe for days, and because a crash between pay and confirm must not lose progress or pay twice.
