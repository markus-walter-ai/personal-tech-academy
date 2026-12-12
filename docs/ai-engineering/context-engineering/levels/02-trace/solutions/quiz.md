# Quiz solutions

- context-engineering-l2-cut: Only before a plain user message that is not a tool result. Otherwise a tool result loses its call, or the roles stop alternating, and the API rejects the request.
- context-engineering-l2-cache: Look for anything that changes early in the prefix, such as a timestamp, request ID or a changing tool list. Also check that stable parts come first and that the prefix is long enough to be cached.
