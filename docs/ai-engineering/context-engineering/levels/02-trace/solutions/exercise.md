# Exercise solution

Clearing: results t1 to t4 keep tool_use_id but their content becomes "[cleared: result no longer needed]"; t5 and t6 stay complete.

Cut: keeping the last 4 messages would start at a tool call or result. The first plain user message from there is message 15, the new question, so the kept part is message 15 and the summary replaces messages 1 to 14.

Before compaction the agent writes to notes, for example "Order 4 address changed (req-1)", "Customer wants delivery after 6 pm", "Open: refund question for order 6". The summary message then says which orders were checked and what was decided; an assistant message follows so that roles alternate before message 15.

Caching order: tools, system prompt, then notes and history. A timestamp or request ID at the start of the system prompt changes the prefix and breaks the cache.
