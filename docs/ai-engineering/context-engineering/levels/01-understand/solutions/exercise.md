# Exercise solution

Parts: system prompt and tool definitions are fixed; the conversation history and the tool results grow every turn.

Places: the return policy is in a document store behind a search tool, loaded only when asked; customer preferences go to a notes file read at session start; order data is fetched by get_order_status each time because it changes.

Order: first clear old tool results (lightest, keeps the structure), then compact old turns into a summary after writing open facts to notes; use a subagent if one subtask needs much reading, such as comparing six shipments, and let it return a short result.

Instructions: "Answer only about this customer's orders and say when you are unsure." "Before you change an order, confirm the change with the customer."
