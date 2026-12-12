# Quiz solutions

- agent-operations-l4-atomic: The rename replaces the file in one atomic step. A crash during writing affects only the temporary file, so the store holds either the old or the new checkpoint, never half of one.
- agent-operations-l4-gap: A crash after a step had its effect but before the checkpoint was saved: the step runs again on resume. Idempotent tools with request IDs make that repeat harmless.
