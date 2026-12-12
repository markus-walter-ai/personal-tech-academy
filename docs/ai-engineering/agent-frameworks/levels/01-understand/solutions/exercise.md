# Exercise solution

The customer asks the agent program. The program sends the question and the tool list to the model. The model returns the tool call `get_order_status("42")` as data. The program sends `GET /orders/42` to the Order Service and returns the result to the model. The model writes the answer.

Reading the order status runs automatically. Changing the delivery address needs a person's approval, for example with human-in-the-loop. A refund tool is not offered at all. These limits are set in the framework configuration or in code; a sentence in the prompt is not enough.

LangGraph and LangChain are building blocks: you design the flow or write the tools for a ready loop. Deep Agents, the Claude Agent SDK and the GitHub Copilot SDK are ready harnesses with built-in tools.
