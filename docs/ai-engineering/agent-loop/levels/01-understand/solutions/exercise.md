# Exercise solution

Turn 1: the program sends the system prompt, the tool definition of get_order_status and the user message. The model answers with stop_reason tool_use and a tool call with ID toolu_01, name get_order_status and input order_id 42. The program calls the Order Service and sends, in turn 2, the full history plus a tool_result with tool_use_id toolu_01 and the content "shipped". The model answers with end_turn and the final text.

Error case: the tool_result for toolu_01 has is_error true and a text such as "Order 42 not found. Valid order numbers have 1 to 3 digits." The model can then ask the customer.

end_turn: show the answer and stop. max_tokens: do not run a cut-off tool call; retry with a higher limit. refusal: stop and run no tool from this turn.
