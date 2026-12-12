# Interview solution

The program sends the system prompt, the tool definitions and the whole conversation, because the API keeps no state. The model answers with text and possibly tool calls; each tool call has an ID, a name and inputs, and the stop reason tool_use says that tools are wanted. The program checks the inputs, runs the tools and appends the model's answer and one message with a tool result for each ID, including errors. Then it calls the model again. The loop ends at end_turn, or at the program's own turn limit; max_tokens and refusal also stop it without running tools.
