# Quiz solutions

- langgraph-l1-concepts: The state is a typed record shared by all nodes of a run. A node is a function that receives the state and returns updates. A conditional edge is a function that reads the state and returns the name of the next node.
- langgraph-l1-checkpointer: The checkpointer saves the state after each step. The thread ID names one run, so the program can pause it, resume it later or continue it after a crash.
