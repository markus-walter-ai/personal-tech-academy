# Interview solution

Each call passes hooks, then deny rules, then the permission mode, then allow rules, and finally the can_use_tool callback; the first check that decides wins. I put rules that must always hold into PreToolUse hooks and deny rules, because they run first in every mode. Safe reads go into allowed_tools so they run without prompts. Risky actions fall through to the callback, which shows the full input to a person and denies unknown tools by default. I avoid bypassPermissions for such agents, since allow lists do not constrain it.
