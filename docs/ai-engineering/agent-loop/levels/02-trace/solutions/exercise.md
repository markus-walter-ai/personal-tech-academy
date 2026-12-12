# Exercise solution

Request 1: [user: question]. Answer 1: text plus tool_use toolu_A get_order_status(42) and toolu_B get_order_status(43), stop_reason tool_use.

Request 2: [user: question, assistant: full answer 1, user: tool_result toolu_A "42: shipped", tool_result toolu_B "Order Service timed out" with is_error true].

Answer 2: tool_use toolu_C get_delivery_date(43) (the model may also retry the status first). Request 3: [user: question, assistant: answer 1, user: results toolu_A and toolu_B, assistant: answer 2, user: tool_result toolu_C]. That is 5 messages.

Each request repeats the whole history, so input tokens grow with every turn and every long tool result.
