# Quiz solutions

- agent-security-l5-contain: Take the smallest step that stops the harm, for example turn off the affected tool or hide the poisoned content. Investigate afterwards, because every minute of analysis before containment can let more data leave.
- agent-security-l5-cost: The agent probably loops, possibly because of injected text. Enforce limits per task on turns, tool calls and tokens, and a money budget per customer; on reaching a limit hand over to a person.
