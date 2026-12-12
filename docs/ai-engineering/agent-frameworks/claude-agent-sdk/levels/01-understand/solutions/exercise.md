# Exercise solution

Built-in tools: Read (and Glob or Grep to find files) limited to the invoice folder; no Bash, Write, Edit, WebFetch or WebSearch.

Custom tools on server crm: mcp__crm__get_customer (read) and mcp__crm__send_reminder (external action).

Controls: allow rules for Read and mcp__crm__get_customer; deny rule for Bash; a PreToolUse hook on mcp__crm__send_reminder that denies reminders for invoices that are not overdue or for customers with a payment plan; the can_use_tool callback shows the full reminder text to a person and allows only on yes, denying unknown tools.

Limits: for example max_turns 10 and max_budget_usd 0.50 per run.
