# Interview solution

I use the SDK when I want a capable Claude agent quickly, for example a coding, file or support agent that I host myself; it gives me the Claude Code loop, context management and tools. For safety I remove built-in tools that the task does not need, add task-shaped custom tools through an in-process MCP server, and allow only safe reads automatically. Business rules sit in PreToolUse hooks, and risky actions go through a permission callback that asks a person. Each run has turn and budget limits.
