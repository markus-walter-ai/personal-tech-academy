# Quiz solutions

- event-driven-architecture-l3-three-questions: Does the caller need the answer now? Then use a direct call. Does one receiver react, perhaps with a backlog? Then use a queue. Do several independent receivers react? Then use an event bus. The third question, what must happen on failure, decides about queues per receiver, undo steps and alarms.
- event-driven-architecture-l3-stream-or-queue: In a queue, a processed message is deleted and reaches one reader. In a stream, records stay for the retention period. Each team keeps its own position and can read last week again.
