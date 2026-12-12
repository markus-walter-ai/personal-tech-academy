# Quiz solutions

- claude-agent-sdk-l2-order: Hooks first, then deny rules (and ask rules from settings), then the permission mode, then allow rules, and finally the can_use_tool callback if nothing decided before.
- claude-agent-sdk-l2-hook: To deny: {'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': '...'}}. For no decision: an empty dict, so the next checks apply.
