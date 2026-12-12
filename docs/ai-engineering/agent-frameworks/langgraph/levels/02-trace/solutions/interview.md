# Interview solution

The checkpointer saves state after each step under a thread ID. A node calls interrupt with a value, for example a question; the run stops, the state is saved and the caller receives the value. Later, possibly from another process, the caller invokes the graph with the same thread and Command(resume=answer). The interrupted node runs again from its start and interrupt returns the answer, so side effects before interrupt repeat. Retry policies repeat failing nodes, so changing nodes must be idempotent, for example keyed by the thread ID.
