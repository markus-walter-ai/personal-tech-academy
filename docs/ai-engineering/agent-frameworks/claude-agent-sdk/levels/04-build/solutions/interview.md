# Interview solution

I write task-shaped tools as async functions with @tool, return is_error for expected failures and make changing tools idempotent with request IDs; they run on an in-process MCP server. The options remove built-in tools the agent does not need, allow only safe reads, register PreToolUse hooks for business rules and a can_use_tool callback that asks a person, and cap turns and budget. Tools, hooks and the callback are plain functions, so I test them offline and for free. Live sessions and evals then check that Claude uses the tools well.
