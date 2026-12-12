# Quiz solutions

- langgraph-l4-threads: A thread keeps its saved state in the checkpointer. If two tests shared an ID, the second would continue the first test's run instead of starting fresh.
- langgraph-l4-saver: InMemorySaver keeps state only in the process memory, so all paused and running threads are lost on restart. Production needs a database-backed checkpointer.
