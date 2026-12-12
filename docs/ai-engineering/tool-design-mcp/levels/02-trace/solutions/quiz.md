# Quiz solutions

- tool-design-mcp-l2-errors: Tool execution failures, such as an unknown order or a business rule, are results with isError true so the model can react. Protocol problems, such as an unknown tool or malformed request, are JSON-RPC errors.
- tool-design-mcp-l2-transport: stdio: the host starts the server as a local subprocess, for example a developer tool. Streamable HTTP: one remote endpoint used by many hosts, with authentication.
