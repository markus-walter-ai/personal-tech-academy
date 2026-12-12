# Quiz solutions

- langgraph-l2-resume: LangGraph runs the interrupted node again from its start. This time the interrupt call returns the resume value instead of pausing, and the node continues.
- langgraph-l2-reducer: Without a reducer each node's update would replace the list, so only the last entry would remain. With operator.add, new items are appended to the existing list.
