# Quiz solutions

- claude-agent-sdk-l4-tools: It passes an empty built-in tool list, so Read, Write, Bash, web tools and the others are not available. Tools from MCP servers in mcp_servers, such as the custom order tools, stay available.
- claude-agent-sdk-l4-allow: The change tool is probably in allowed_tools, which approves it before the callback runs, or the agent runs in a permissive mode such as bypassPermissions. Remove it from the allow list and use the default mode.
