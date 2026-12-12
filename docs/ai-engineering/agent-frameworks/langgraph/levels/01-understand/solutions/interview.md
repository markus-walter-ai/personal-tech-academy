# Interview solution

LangGraph is a library that models agents and workflows as graphs: nodes are functions, edges choose the next node, and all nodes share a typed state. A checkpointer saves the state after each step under a thread ID, so runs can pause for people, survive crashes and resume. I use it when I need control of the flow, approval steps or long-running, durable work, with any model provider. It does not come with ready tools or prompts; for a ready coding agent I would use a harness such as the Claude Agent SDK.
