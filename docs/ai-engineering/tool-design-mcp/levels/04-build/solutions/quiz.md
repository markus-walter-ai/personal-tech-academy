# Quiz solutions

- tool-design-mcp-l4-toolerror: The SDK passes the message of a ToolError to the client as an isError result. Any other exception becomes the generic text "Error executing tool ...", which gives the model no hint.
- tool-design-mcp-l4-stdio: Output printed to standard output corrupts the MCP messages; log to standard error. Or the subprocess uses another Python or path where a package or module is missing.
