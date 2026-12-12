# Interview solution

I write few task-shaped tools as typed functions; the SDK turns docstrings and type hints into the definition and output schema. Each tool validates its inputs strictly and raises ToolError with a message that says what to do next. Changing tools take a request ID and store the result with the change in one transaction, so retries are safe. I test the logic in-process with the SDK client and run one test that starts the server over its real transport. For production I add authentication, Streamable HTTP for shared use, rate limits and logging to standard error.
