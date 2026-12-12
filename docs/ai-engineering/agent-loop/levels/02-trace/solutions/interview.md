# Interview solution

First I check the stop reason. Only tool_use runs tools; with max_tokens a tool call may be cut off, and with refusal nothing from the turn runs. Every tool call gets a result with its ID in one user message, errors marked with is_error and a specific text. I validate tool inputs, because the model filled them. A turn limit stops loops without progress, and after the loop I check whether the last stop reason was end_turn. I also watch the growing history: long tool results are resent every turn and raise cost and latency.
