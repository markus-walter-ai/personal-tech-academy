# Quiz solutions

- claude-agent-sdk-l1-harness: It provides the Claude Code harness: the agent loop, context management, built-in file, shell and web tools, and configurable hooks, permissions and limits. With a manual loop you write all of this yourself.
- claude-agent-sdk-l1-names: Write an async function with the @tool decorator, put it on a server with create_sdk_mcp_server, and pass the server in mcp_servers. Claude sees it as mcp__<server>__<tool>.
